"""E3/E4: reuse E1 dataset, OCR and metrics; no change to P implementation."""
from pathlib import Path
import hashlib
import inspect
import json
import platform
import subprocess
import sys

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from experiments.e1_core import load_dataset, load_image, score, summarize, LEVELS
from src.baseline import run_baseline, read_plate
from src.proposed import run_proposed

VARIANTS = ['baseline', 'P_full', 'P_no_homo', 'P_no_clahe', 'P_otsu']
# Predeclared sweep order: from less to more severe additional stress.
AXES = {'glare_gain': [0, 1, 2, 4, 8, 16],
        'shadow_factor': [1.0, .5, .15, .06, .04, .02],
        'shadow_edge_px': [40, 10, 5, 2, 1]}
# A provisional common operational cutoff; TV1/TV5 must approve before full run.
CER_LIMIT = 0.50


def load_params():
    path = ROOT / 'results/e2/best_params.json'
    params = json.loads(path.read_text(encoding='utf-8-sig'))
    params = dict(params)
    params['tile_grid_size'] = tuple(params['tile_grid_size'])
    required = {'d0', 'clip_limit', 'tile_grid_size', 'block_size', 'c_val'}
    if not required <= params.keys():
        raise ValueError('E2 best_params.json is incomplete')
    if {'use_homomorphic', 'use_clahe', 'use_adaptive'} & params.keys():
        raise ValueError('E2 params must not contain ablation switches')
    sig = inspect.signature(run_proposed)
    sig.bind(np.zeros((32, 100, 3), np.uint8), **params,
             use_homomorphic=True, use_clahe=True)
    return params



def validate_e2(dev):
    """Check E2 sweep coverage; this is not proof of provenance."""
    table = pd.read_csv(ROOT / 'results/e2/e2_scores.csv', dtype={'image': str})
    expected = {'d0': [10., 30., 60.], 'clip_limit': [1., 2., 4.],
                'block_size': [11., 19., 31.]}
    names = set(dev.filename)
    if set(table.sweep) != set(expected) or len(table) != 9 * len(dev):
        raise ValueError('E2 sweep does not cover all 214 Dev images; rerun E2')
    for sweep, values in expected.items():
        part = table[table.sweep == sweep]
        if set(part.value.astype(float)) != set(values):
            raise ValueError(f'E2 unexpected values for {sweep}')
        for value in values:
            group = part[part.value.astype(float) == value]
            if len(group) != len(dev) or set(group.image) != names:
                raise ValueError(f'E2 incomplete or wrong dataset: {sweep}={value}')
    print('PASS: E2 scores cover all 214 Dev images in 9 configurations')


def binary_for(image, method, params):
    if method == 'baseline':
        return run_baseline(image)
    if method not in VARIANTS:
        raise ValueError(f'Unknown method: {method}')
    out = run_proposed(image, **params,
                       use_homomorphic=method != 'P_no_homo',
                       use_clahe=method != 'P_no_clahe')
    if method == 'P_otsu':
        # Exactly replace adaptive threshold with global Otsu on the SAME CLAHE output.
        return cv2.threshold(out['clahe'], 0, 255,
                             cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    return out['binary']


def evaluate(row, image, method, params):
    prediction = read_plate(binary_for(image, method, params), lines=1)
    return {'filename': row.filename, 'level': row.illumination_level,
            'method': method, **score(prediction, row.ground_truth)}


def run_e3(test, params):
    rows = []
    for row in test.itertuples(index=False):
        image = load_image(row)
        for method in VARIANTS:
            rows.append(evaluate(row, image, method, params))
    frame = pd.DataFrame(rows)
    assert len(frame) == len(test) * len(VARIANTS)
    assert not frame.duplicated(['filename', 'method']).any()
    return frame


def verify_e1(frame):
    """Fail if the reference Baseline differs; compare per-image rather than only means."""
    old = pd.read_csv(ROOT / 'results/e1/details.csv', dtype={'filename': str,
                      'prediction': str, 'ground_truth': str}, keep_default_na=False)
    new = frame[frame.method == 'baseline']
    cols = ['filename', 'ground_truth', 'prediction', 'edit_distance', 'cer',
            'character_accuracy', 'exact_match']
    a = old[cols].sort_values('filename').reset_index(drop=True)
    b = new[cols].sort_values('filename').reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b, check_dtype=False, atol=1e-10, rtol=1e-10)
    print('PASS: E3 Baseline matches E1 per image')


def stress(image, axis, value):
    """Deterministic spatial illumination; preserve original text, size and geometry."""
    h, w = image.shape[:2]
    x = np.arange(w, dtype=np.float32)[None, :]
    if axis == 'glare_gain':
        # Local smooth highlight, concentrated near the right-middle of the plate.
        y = np.arange(h, dtype=np.float32)[:, None]
        mask = np.exp(-0.5 * (((x - .70 * (w-1)) / (.13*w))**2
                             + ((y - .50 * (h-1)) / (.30*h))**2))
        factor = 1 + value * mask
    elif axis in ('shadow_factor', 'shadow_edge_px'):
        # Left-hand shadow with a linear transition centered at the image midpoint.
        # Sweep depth d at fixed width; sweep width at fixed depth d=0.2.
        depth, width = (value, 40.0) if axis == 'shadow_factor' else (.2, float(value))
        mask = np.clip(.5 - (x - (w-1)/2) / width, 0, 1)
        factor = 1 - (1-depth)*mask
    else:
        raise ValueError(axis)
    return np.rint(np.clip(image.astype(np.float32) * factor[..., None],
                          0, 255)).astype(np.uint8)


def run_e4(test, params, axes=AXES):
    rows = []
    for axis, values in axes.items():
        for order, value in enumerate(values):
            for row in test.itertuples(index=False):
                image = load_image(row)
                changed = stress(image, axis, value)
                # Saturation diagnostic, not a segmentation metric.
                sat = float((cv2.cvtColor(changed, cv2.COLOR_BGR2GRAY) == 255).mean())
                for method in ['baseline', 'P_full', 'P_no_homo']:
                    rows.append({'axis': axis, 'step': order, 'value': value,
                                 'saturated_fraction': sat,
                                 **evaluate(row, changed, method, params)})
            print(f'E4: {axis}={value} | {len(test)} images × 3 methods', flush=True)
    frame = pd.DataFrame(rows)
    assert len(frame) == len(test) * sum(map(len, axes.values())) * 3
    assert not frame.duplicated(['filename','axis','step','method']).any()
    return frame


def breakpoints(summary):
    results = []
    for (axis, method), group in summary.groupby(['axis', 'method'], sort=False):
        group = group.sort_values('step')
        failing = group[group.macro_cer > CER_LIMIT]
        if failing.empty:
            results.append(dict(axis=axis, method=method, status='not_observed', value=None))
            continue
        first = failing.iloc[0]
        results.append(dict(axis=axis, method=method,
                            status='fails_at_first_level' if first.step == 0 else 'first_crossing',
                            value=float(first.value), macro_cer=float(first.macro_cer)))
    return {'criterion': f'first sampled macro CER > {CER_LIMIT:.2f}; not necessarily persistent failure',
            'threshold': CER_LIMIT, 'results': results}


def run_info(params):
    paths = ['data/metadata.csv', 'results/e2/best_params.json', 'src/baseline.py',
             'src/proposed.py', 'src/metrics.py', 'experiments/e1_core.py',
             'experiments/e3_e4_core.py']
    return {'python': platform.python_version(), 'opencv': cv2.__version__,
            'numpy': np.__version__, 'pandas': pd.__version__,
            'tesseract': subprocess.check_output(['tesseract','--version'], text=True).splitlines()[0],
            'ocr_language': 'eng', 'psm': 7, 'primary_metric': 'macro_cer',
            'params': params, 'axes': AXES, 'cer_limit': CER_LIMIT,
            'sha256': {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}}

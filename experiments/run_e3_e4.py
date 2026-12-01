"""Run E3/E4 after E2 parameters and breakpoint protocol are approved."""
from pathlib import Path
import argparse
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.e3_e4_core import (ROOT, AXES, CER_LIMIT, VARIANTS, LEVELS, load_dataset,
    load_params, load_image, run_e3, run_e4, verify_e1, summarize, breakpoints, run_info,
    binary_for, stress, validate_e2)


def plot_e3(summary):
    table = summary.pivot(index='method', columns='level', values='macro_cer')
    ax = table.reindex(VARIANTS)[LEVELS].plot.bar(figsize=(10, 4), rot=15)
    ax.set_ylabel('Macro CER (lower is better)')
    ax.set_title('E3: Ablation by illumination stratum')
    ax.figure.tight_layout()
    return ax.figure


def plot_e4(summary):
    fig, axes = plt.subplots(1, 3, figsize=(15, 4), layout='constrained')
    for ax, (axis, values) in zip(axes, AXES.items()):
        for method, data in summary[summary.axis == axis].groupby('method', sort=False):
            data = data.sort_values('step')
            ax.plot(data.step, data.macro_cer, 'o-', label=method)
        ax.axhline(CER_LIMIT, linestyle=':', color='gray', label='CER limit')
        ax.set_xticks(range(len(values)), [str(v) for v in values])
        ax.set(xlabel=axis, ylabel='Macro CER', title=axis)
        ax.legend(fontsize=8)
    return fig


def plot_example(test, params):
    # Fixed selection, independent of the OCR result.
    row = next(test[test.illumination_level == LEVELS[-1]].sort_values('filename').itertuples(index=False))
    image = load_image(row)
    fig, axes = plt.subplots(2, 3, figsize=(12, 5), layout='constrained')
    axes[0,0].imshow(image[:,:,::-1]); axes[0,0].set_title('Original')
    for ax, method in zip(axes.flat[1:], VARIANTS):
        ax.imshow(binary_for(image, method, params), cmap='gray', vmin=0, vmax=255)
        ax.set_title(method)
    for ax in axes.flat: ax.axis('off')
    fig.suptitle(f'{row.filename} | GT: {row.ground_truth}')
    return fig


def save_e3(frame, test, params, out):
    out.mkdir(parents=True, exist_ok=True)
    summary = summarize(frame, ['method', 'level'])
    total = summarize(frame, ['method']).assign(level='all')
    frame.to_csv(out/'details.csv', index=False, encoding='utf-8-sig')
    pd.concat([summary, total], ignore_index=True).to_csv(out/'summary.csv', index=False, encoding='utf-8-sig')
    for name, fig in [('ablation.png', plot_e3(summary)), ('comparison_example.png', plot_example(test, params))]:
        fig.savefig(out/name, dpi=130); plt.close(fig)
    (out/'run_info.json').write_text(json.dumps(run_info(params), indent=2), encoding='utf-8')
    return summary, total


def save_e4(frame, params, out, test):
    if len(test) == 32:
        verify_e1(frame[(frame.axis == 'glare_gain') & (frame.value == 0)])
        verify_e1(frame[(frame.axis == 'shadow_factor') & (frame.value == 1)])
    out.mkdir(parents=True, exist_ok=True)
    summary = summarize(frame, ['axis','step','value','method'])
    sat = frame.groupby(['axis','step','value','method'], sort=False).saturated_fraction.mean().reset_index()
    summary = summary.merge(sat, on=['axis','step','value','method'], validate='one_to_one')
    by_level = summarize(frame, ['axis','step','value','method','level'])
    frame.to_csv(out/'details.csv', index=False, encoding='utf-8-sig')
    summary.to_csv(out/'summary.csv', index=False, encoding='utf-8-sig')
    by_level.to_csv(out/'summary_by_level.csv', index=False, encoding='utf-8-sig')
    (out/'breakpoint.json').write_text(json.dumps(breakpoints(summary), indent=2), encoding='utf-8')
    (out/'run_info.json').write_text(json.dumps(run_info(params), indent=2), encoding='utf-8')
    fig = plot_e4(summary); fig.savefig(out/'stress_curves.png', dpi=130); plt.close(fig)
    # Show a deterministic example at the strongest stress on each axis.
    row = next(test[test.illumination_level == LEVELS[-1]].sort_values('filename').itertuples(index=False))
    image = load_image(row)
    fig, axs = plt.subplots(3, 4, figsize=(13, 7), layout='constrained')
    for axes, (axis, values) in zip(axs, AXES.items()):
        value = values[-1]
        changed = stress(image, axis, value)
        axes[0].imshow(changed[:,:,::-1]); axes[0].set_title(f'{axis}={value}')
        for ax, method in zip(axes[1:], ['baseline','P_full','P_no_homo']):
            record = frame[(frame.filename == row.filename) & (frame.axis == axis)
                           & (frame.value == value) & (frame.method == method)].iloc[0]
            ax.imshow(binary_for(changed, method, params), cmap='gray', vmin=0, vmax=255)
            ax.set_title(f'{method} | CER {record.cer:.1%}\n{record.prediction or "(empty)"}')
        for ax in axes: ax.axis('off')
    fig.suptitle(f'Strongest sampled stress: {row.filename} | GT {row.ground_truth}')
    fig.savefig(out/'stress_example.png', dpi=130); plt.close(fig)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--smoke', action='store_true', help='3 Test images, 2 values per axis; no saved outputs')
    parser.add_argument('--confirm-protocol', action='store_true', help='Confirm E2 parameters and E4 protocol with TV1/TV5')
    parser.add_argument('--only', choices=['e3','e4','both'], default='both')
    args = parser.parse_args()
    dev, test = load_dataset()
    params = load_params()
    if args.smoke:
        small = pd.concat([test[test.illumination_level == l].sort_values('filename').head(1) for l in LEVELS])
        print(run_e3(small, params)[['filename','method','cer']].to_string(index=False))
        frame = run_e4(small, params, {k:[v[0],v[-1]] for k,v in AXES.items()})
        print('PASS: smoke', len(frame), 'E4 records; no files overwritten')
        return
    if not args.confirm_protocol:
        parser.error('Approve E2 parameters and E4 protocol first, then use --confirm-protocol')
    validate_e2(dev)
    out = ROOT/'results'
    if args.only in ('e3','both'):
        frame = run_e3(test, params)
        verify_e1(frame)
        summary, total = save_e3(frame, test, params, out/'e3')
        print(summary.to_string(index=False)); print(total.to_string(index=False))
    if args.only in ('e4','both'):
        summary = save_e4(run_e4(test, params), params, out/'e4', test)
        print(summary.to_string(index=False))

if __name__ == '__main__':
    main()

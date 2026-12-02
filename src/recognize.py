"""Tách ký tự (CCL) + nhận dạng bằng so khớp mẫu — DÙNG CHUNG cho baseline và P
để so sánh công bằng: khác biệt chỉ nằm ở bước tạo ảnh nhị phân."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imgops import connected_components, resize_bilinear

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DIGITS = "0123456789"
LETTERS = "ACEFGHKLMNPSTUVXYZ"
TW, TH = 16, 28
_templates = None


def render_glyph(ch, size=50):
    f = ImageFont.truetype(FONT, size)
    im = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(im).text((size // 2, size // 4), ch, fill=255, font=f)
    return np.asarray(im) > 128


def crop_bbox(m):
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def norm_glyph(m):
    return resize_bilinear(crop_bbox(m).astype(float), TH, TW)


def templates():
    global _templates
    if _templates is None:
        _templates = {}
        for c in DIGITS + LETTERS:
            t = norm_glyph(render_glyph(c)); t = t - t.mean()
            _templates[c] = t / (np.linalg.norm(t) + 1e-9)
    return _templates


def segment(bw, min_h=0.30, max_h=0.85, max_w=0.20):
    H, W = bw.shape
    lab, n = connected_components(bw)
    comps = []
    if n == 0:
        return comps
    ys, xs = np.nonzero(lab)
    ids = lab[ys, xs]
    for i in range(1, n + 1):
        sel = ids == i
        if sel.sum() <= 30:
            continue
        y, x = ys[sel], xs[sel]
        h = y.max() - y.min() + 1; w = x.max() - x.min() + 1
        if min_h * H <= h <= max_h * H and 0.05 * H <= w <= max_w * W:
            m = (lab[y.min():y.max() + 1, x.min():x.max() + 1] == i)
            comps.append((int(x.min()), int(y.min()), int(x.max()), int(y.max()), m))
    comps.sort(key=lambda c: c[0])
    return comps


def recognize(bw):
    T = templates()
    text, boxes = "", []
    for x0, y0, x1, y1, m in segment(bw):
        g = norm_glyph(m); g = g - g.mean(); g = g / (np.linalg.norm(g) + 1e-9)
        text += max(T, key=lambda c: float((T[c] * g).sum()))
        boxes.append((x0, y0, x1, y1))
    return text, boxes

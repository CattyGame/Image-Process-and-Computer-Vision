"""Dựng 3 slide TV4: Pipeline P + E2 + bàn giao (python-pptx)."""
import os

from pptx import Presentation
from pptx.util import Inches, Pt

BASE = os.path.join(os.path.dirname(__file__), "..")
E2 = os.path.join(BASE, "results", "e2")
OUT = os.path.join(E2, "TV4_slides_P_E2.pptx")

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def add_text(slide, left, top, width, height, text, size=18, bold=False):
    box = slide.shapes.add_textbox(Inches(left), Inches(top),
                                   Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(size)
        p.font.bold = bold and i == 0
    return box


def add_title(slide, text):
    add_text(slide, 0.5, 0.15, 12.3, 0.8, text, size=30, bold=True)


# ---- Slide 1: Pipeline P ----
s1 = prs.slides.add_slide(blank)
add_title(s1, "Phương pháp đề xuất P: Homomorphic → CLAHE → Adaptive")
add_text(s1, 0.5, 1.1, 12.3, 1.6,
         "1. Ảnh xám (grayscale) — đầu vào chuẩn\n"
         "2. Homomorphic (Ch.2): ln I = ln L + ln R → FFT + lọc thông cao — nén chiếu sáng L, giữ R (nét ký tự)\n"
         "3. CLAHE (Ch.2): cân bằng tương phản cục bộ tile 8×8 + clip_limit — ký tự vùng tối nổi lên mà không cháy vùng sáng\n"
         "4. Adaptive Threshold (Ch.4): ngưỡng Gauss theo cửa sổ từng vùng — 1 ngưỡng toàn cục không tồn tại",
         size=17)
s1.shapes.add_picture(os.path.join(E2, "strip_best_kaggle_dev_car_200_jpg.png"),
                      Inches(0.7), Inches(3.0), width=Inches(11.9))
add_text(s1, 0.5, 6.7, 12.3, 0.6,
         "Vd ảnh nặng kaggle_dev_car_200.jpg: ký tự \"30F-729.28\" tách sạch. "
         "Chốt: san phẳng chiếu sáng toàn cục trước, rồi mới nâng tương phản cục bộ và tách ngưỡng theo vùng "
         "(Mức 2 thang tính mới).",
         size=16)

# ---- Slide 2: E2 ----
s2 = prs.slides.add_slide(blank)
add_title(s2, "E2: Khảo sát tham số trên tập Dev biển Việt (214 ảnh, không dùng Test)")
add_text(s2, 0.5, 1.1, 5.8, 4.2,
         "Tham số | Giá trị (mean eta, 214 ảnh Dev) | Chốt & vì sao\n"
         "d0 | 10: 0.4440 / 30: 0.3762 / 60: 0.3706 | d0=10: ảnh crop nhỏ, d0 lớn cắt vào nét ký tự\n"
         "clip_limit | 1.0: 0.3659 / 2.0: 0.3762 / 4.0: 0.4138 | clip=4.0: ký tự vùng tối tách rõ nhất\n"
         "block_size | 11: 0.3390 / 19: 0.3762 / 31: 0.4044 | block=31: nền ổn định, không vỡ nét\n"
         "\neta = độ tách lớp Otsu (không cần OCR). Đánh đổi: clip 4.0 khuếch đại cả nhiễu nền "
         "(n_cc, fg_ratio tăng) nhưng ngoài vùng ký tự.",
         size=16)
s2.shapes.add_picture(
    os.path.join(E2, "sweep_clip_limit_kaggle_dev_car_183_jpg.png"),
    Inches(6.7), Inches(1.3), width=Inches(5.9))
add_text(s2, 6.7, 5.6, 5.9, 1.6,
         "Ảnh nhẹ car_183 (30F-76935): clip 1.0→2.0→4.0, eta 0.075→0.384→0.531 — "
         "ký tự từ vỡ vụn thành liền nét.\nNguồn: results/e2/e2_scores.csv (1926 dòng) + sweep_*.png",
         size=15)

# ---- Slide 3: chốt + bàn giao ----
s3 = prs.slides.add_slide(blank)
add_title(s3, "Tham số chốt & chuyển giao E3/E4")
add_text(s3, 0.5, 1.1, 6.0, 4.5,
         'best_params.json (trên Dev):\n'
         '{\n  "d0": 10.0, "gamma_l": 0.5, "gamma_h": 1.5,\n'
         '  "clip_limit": 4.0, "tile_grid_size": [8, 8],\n'
         '  "block_size": 31, "c_val": 9\n}',
         size=20)
add_text(s3, 6.8, 1.1, 6.0, 5.5,
         "Bàn giao TV5 (E3/E4):\n"
         "• json.load + tuple(tile_grid_size) → run_proposed\n"
         "• E3: use_homomorphic=False / use_clahe=False để ablation\n"
         "• E4: tăng cường độ C đến điểm gãy\n"
         "Bàn giao TV1: pipeline + README để tích hợp\n\n"
         "Dự đoán điểm gãy (chờ E4 kiểm chứng):\n"
         "• Chói bão hòa pixel (255): mất R hoàn toàn\n"
         "• Biên bóng sắc bị nhầm thành cạnh ký tự",
         size=17)

prs.save(OUT)
print("Da luu:", OUT)

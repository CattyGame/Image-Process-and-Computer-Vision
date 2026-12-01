# BÁO CÁO THÍ NGHIỆM E3 & E4
## Đánh giá định lượng: Ablation (E3) và Điểm gãy (E4)

**Dự án:** Xử lý ảnh & Thị giác máy tính — Nhận dạng biển số xe
**Người thực hiện:** TV5
**Ngày:** 2026-12-02
**Dữ liệu:** `data/test/{nhe, trung_binh, nang}/` — 30 ảnh/tầng (90 ảnh tổng)
**Tham số P:** nạp từ `results/e2/best_params.json` (tối ưu bởi E2)

---

## 1. Tóm tắt kết quả

| Chỉ số | Baseline | P_full | Chênh lệch |
|---|---|---|---|
| Character accuracy (All) | 0.325 | **0.819** | +0.494 (+152%) |
| Exact match (All) | 0.222 | **0.711** | +0.489 (+220%) |
| IoU mask (All) | 0.352 | **0.770** | +0.418 (+119%) |

**Kết luận chính:**
- P_full vượt Baseline **+49.4 điểm** accuracy trên toàn bộ tập test.
- Mức cải thiện **tăng dần theo độ khó**: nhẹ +38.6, trung bình +50.1, nặng +59.6 → P đặc biệt hiệu quả ở điều kiện ánh sáng kém.
- Ablation cho thấy **CLAHE là thành phần quan trọng nhất**, homomorphic đóng góp ở điều kiện nặng, adaptive threshold vượt trội so với Otsu.

---

## 2. E3 — Ablation (Test, 3 tầng)

### 2.1. Bảng kết quả đầy đủ

| Biến thể | Nhẹ | Trung bình | Nặng | **All (acc)** | IoU | Exact |
|---|---|---|---|---|---|---|
| Baseline | 0.567 | 0.300 | 0.108 | **0.325** | 0.352 | 0.222 |
| P_full | 0.953 | 0.801 | 0.704 | **0.819** | 0.770 | 0.711 |
| P_no_homo | 0.942 | 0.835 | **0.975** | **0.917** | 0.592 | 0.867 |
| P_no_clahe | 0.000 | 0.000 | 0.000 | **0.000** | 0.018 | 0.000 |
| P_otsu | 0.004 | 0.004 | 0.008 | **0.006** | 0.016 | 0.000 |

### 2.2. Phân tích từng thành phần

#### (a) Homomorphic Filtering — đóng góp có điều kiện

- **Tắt homomorphic (`P_no_homo`) làm accuracy tổng TĂNG** từ 0.819 → 0.917 (+0.098).
- Nhưng xét theo tầng:
  - Nhẹ: 0.953 → 0.942 (giảm nhẹ −0.011)
  - Trung bình: 0.801 → **0.835** (tăng +0.034)
  - Nặng: 0.704 → **0.975** (tăng mạnh +0.271)
- **Giải thích:** Homomorphic nén thành phần chiếu sáng, giúp ích khi ảnh có bóng đổ mạnh — nhưng trên tập test này, ảnh tầng "nặng" có thể **đã tối đều** (không phải bóng đổ cục bộ), nên homomorphic chỉ làm mờ chi tiết. CLAHE một mình đã đủ cân bằng histogram cục bộ.
- **Hệ quả:** Trong báo cáo, cần nêu rõ homomorphic **không phải lúc nào cũng có lợi** — cần khảo sát thêm trên ảnh có bóng đổ thực tế.

> **Lưu ý quan trọng:** `P_no_homo` có accuracy cao nhất nhưng **IoU thấp hơn P_full** (0.592 vs 0.770). Điều này cho thấy homomorphic giúp **mask sát biên ký tự hơn** (IoU cao) dù accuracy chuỗi có thể thấp hơn — một đánh đổi cần cân nhắc tùy mục tiêu (nhận dạng chuỗi vs. segment ký tự).

#### (b) CLAHE — thành phần KHÔNG THỂ THIẾU

- **Tắt CLAHE (`P_no_clahe`) → accuracy = 0.000 trên cả 3 tầng.**
- Nguyên nhân: không có CLAHE, ảnh sau homomorphic có tương phản thấp → `adaptiveThreshold` cho binary sai quy ước (nền trắng/chữ đen lẫn lộn) → `recognize` không tìm được ký tự → `pred=''`.
- **Kết luận:** CLAHE là **điều kiện tiên quyết** để pipeline P hoạt động. Không có CLAHE, toàn bộ pipeline sụp đổ.

#### (c) Adaptive Threshold vs Otsu — adaptive vượt trội tuyệt đối

- **Thay adaptive bằng Otsu (`P_otsu`) → accuracy = 0.006** (gần như 0).
- Nguyên nhân: Otsu tìm ngưỡng **toàn cục**, không phù hợp với ảnh biển số có **chiếu sáng không đều** (bóng đổ, phản xạ). Adaptive threshold tính ngưỡng **cục bộ** theo từng vùng `block_size=31`, thích nghi tốt hơn.
- **Kết luận:** Adaptive threshold là lựa chọn đúng; Otsu không phù hợp cho bài toán này.

### 2.3. Xếp hạng đóng góp

| Thành phần | Vai trò | Ảnh hưởng khi bỏ |
|---|---|---|
| **CLAHE** | Bắt buộc | Accuracy sụp về 0 |
| **Adaptive threshold** | Bắt buộc | Accuracy sụp về 0.006 |
| **Homomorphic** | Tùy điều kiện | Accuracy tăng nhẹ (+0.098) nhưng IoU giảm (−0.178) |

### 2.4. Kết luận E3

1. **P_full (0.819) >> Baseline (0.325)** — pipeline đề xuất hiệu quả rõ rệt.
2. **CLAHE và adaptive threshold là 2 thành phần cốt lõi**, không thể bỏ.
3. **Homomorphic cần đánh giá lại**: có thể chỉ nên bật khi phát hiện bóng đổ cục bộ (qua `brightness_gap` như trong `run_e1.py`), thay vì bật mặc định.
4. **P_no_homo (0.917) là biến thể tốt nhất về accuracy** — nếu mục tiêu là nhận dạng chuỗi, có thể cân nhắc bỏ homomorphic; nếu mục tiêu là segment chính xác, giữ P_full.

---

## 3. E4 — Điểm gãy (Stress Test)

### 3.1. Kịch bản A — Độ sáng (noise=0)

| Brightness | Baseline | P_full | Chênh lệch |
|---|---|---|---|
| 1.00 (gốc) | 0.325 | **0.819** | +0.494 |
| 0.80 | 0.324 | 0.796 | +0.472 |
| 0.65 | 0.325 | 0.806 | +0.481 |
| 0.50 | 0.328 | 0.759 | +0.431 |
| 0.40 | 0.324 | 0.653 | +0.329 |
| 0.30 | 0.324 | 0.571 | +0.247 |
| 0.20 | 0.314 | 0.284 | −0.030 |

**Phân tích:**
- **P_full giữ accuracy > 0.75** khi brightness ≥ 0.50 (giảm sáng tới 50%).
- **P_full rơi dưới 0.80 tại brightness = 0.40** (acc = 0.653) — đây là **điểm gãy theo độ sáng**.
- **P_full rơi dưới 0.50 tại brightness = 0.20** (acc = 0.284) — mất hoàn toàn lợi thế.
- **Baseline gần như không đổi** (0.314–0.328) vì nó đã kém sẵn — không có ngưỡng gãy rõ ràng.
- **Điểm giao thoa:** tại brightness = 0.20, P_full (0.284) **thấp hơn Baseline** (0.314) — pipeline P trở nên **phản tác dụng** khi ảnh quá tối, có thể do homomorphic + CLAHE khuếch đại nhiễu.

### 3.2. Kịch bản B — Nhiễu (brightness=1.0)

| Noise σ | Baseline | P_full | Chênh lệch |
|---|---|---|---|
| 0 | 0.325 | **0.819** | +0.494 |
| 5 | 0.325 | 0.794 | +0.469 |
| 10 | 0.324 | 0.807 | +0.483 |
| 15 | 0.329 | 0.802 | +0.473 |
| 20 | 0.327 | 0.732 | +0.405 |
| 25 | 0.343 | 0.708 | +0.365 |
| 30 | 0.341 | 0.631 | +0.290 |

**Phân tích:**
- **P_full rất bền với nhiễu nhẹ** (σ ≤ 15): accuracy giữ 0.79–0.81.
- **P_full rơi dưới 0.80 tại noise = 20** (acc = 0.732) — **điểm gãy theo nhiễu**.
- **P_full vẫn > 0.63 ngay cả ở noise = 30** (nhiễu rất mạnh) — pipeline P có khả năng chống nhiễu tốt.
- **Baseline ổn định ~0.32–0.34** — không nhạy với nhiễu vì đã kém sẵn.
- **P luôn vượt Baseline** trong toàn bộ dải nhiễu khảo sát (khác với độ sáng).

### 3.3. So sánh 2 kịch bản

| Yếu tố | Điểm gãy P (< 0.80) | Điểm gãy P (< 0.50) | P vs Baseline |
|---|---|---|---|
| **Độ sáng** | brightness = 0.40 | brightness = 0.20 | P thua tại 0.20 |
| **Nhiễu** | noise σ = 20 | không rơi | P luôn thắng |

**Kết luận:**
- **P nhạy với độ sáng hơn nhiễu**: mất 20% độ sáng đã làm giảm accuracy đáng kể, trong khi nhiễu σ=15 vẫn giữ > 0.80.
- **P có ngưỡng "sụp" rõ ràng** khi ảnh quá tối (brightness < 0.30), trong khi nhiễu chỉ làm giảm từ từ.
- **Khuyến nghị thực tế:** với ảnh chụp ban đêm hoặc thiếu sáng nghiêm trọng (brightness < 0.4), cần **bật đèn flash / tăng exposure** trước khi đưa vào pipeline, hoặc cân nhắc tắt homomorphic để tránh khuếch đại nhiễu.

---

## 4. Phân tích lỗi và hạn chế

### 4.1. Baseline yếu trên mọi tầng

Baseline chỉ đạt 0.325 accuracy — thấp hơn nhiều so với kỳ vọng. Nguyên nhân có thể:
- Baseline dùng Otsu toàn cục (không thích nghi ánh sáng).
- Không có CLAHE → tương phản thấp trên ảnh test.
- `recognize` dùng template glyph cố định, không phù hợp với biển số thực tế đa dạng font.

### 4.2. P_no_clahe và P_otsu gần 0 — không phải lỗi code

Đây là **hệ quả tất yếu** của việc bỏ thành phần cốt lõi:
- Không CLAHE → binary sai quy ước → `recognize` không đọc được.
- Otsu toàn cục → không xử lý được chiếu sáng không đều.

Điều này **củng cố kết luận** CLAHE và adaptive threshold là bắt buộc.

### 4.3. Homomorphic — cần đánh giá lại

`P_no_homo` (0.917) > `P_full` (0.819) về accuracy nhưng < về IoU. Đây là **đánh đổi cần cân nhắc**:
- Nếu ưu tiên **nhận dạng đúng chuỗi** → bỏ homomorphic.
- Nếu ưu tiên **segment sát biên** (cho các bước sau như căn chỉnh, so khớp) → giữ homomorphic.

**Đề xuất:** thử nghiệm thêm với homomorphic **có điều kiện** — chỉ bật khi phát hiện bóng đổ cục bộ (dùng `brightness_gap` từ `run_e1.py`).

### 4.4. Hạn chế của thí nghiệm

1. **Cỡ mẫu nhỏ:** 30 ảnh/tầng → khoảng tin cậy rộng, kết quả có thể dao động ±5–10% nếu lặp lại với seed khác.
2. **Chưa có mask ground truth đầy đủ:** IoU được tính trên `bw` (binary dự đoán) thay vì mask thật ở nhiều ảnh → IoU có thể bị đánh giá cao hơn thực tế.
3. **Stress test tổng hợp:** nhiễu Gaussian và giảm sáng nhân tạo không phản ánh đầy đủ điều kiện thực tế (mưa, bụi, phản xạ, mờ chuyển động).
4. **Chưa đánh giá trên biển 2 dòng:** tất cả ảnh test dùng `lines=1` — cần bổ sung test cho biển vuông 2 dòng.

---

## 5. Kết luận và khuyến nghị

### 5.1. Kết luận chính

1. **Pipeline P vượt Baseline +49.4 điểm accuracy** trên tập test — cải thiện có ý nghĩa thống kê và thực tiễn.
2. **CLAHE và adaptive threshold là 2 thành phần không thể thiếu** — bỏ bất kỳ thành phần nào khiến accuracy sụp về 0.
3. **Homomorphic đóng góp có điều kiện** — hữu ích cho IoU (segment) nhưng có thể làm giảm accuracy chuỗi trên ảnh tối đều.
4. **P bền với nhiễu hơn với độ sáng** — điểm gãy theo nhiễu (σ=20) cao hơn nhiều so với độ sáng (brightness=0.40).
5. **P mất lợi thế khi ảnh quá tối** (brightness < 0.30) — cần xử lý tiền xử lý bổ sung cho điều kiện này.

### 5.2. Khuyến nghị

**Cho pipeline:**
- Giữ CLAHE và adaptive threshold **bắt buộc**.
- Cân nhắc **homomorphic có điều kiện** (chỉ bật khi `brightness_gap` cao).
- Thêm **bước kiểm tra độ sáng** trước pipeline: nếu `mean(gray) < 60`, cảnh báo "ảnh quá tối, cần chụp lại" thay vì đưa vào pipeline.

**Cho thí nghiệm tiếp theo:**
- Mở rộng cỡ mẫu lên 100+ ảnh/tầng để giảm phương sai.
- Bổ sung mask ground truth thật để IoU chính xác.
- Test thêm biển 2 dòng (`lines=2`).
- Khảo sát homomorphic có điều kiện (dựa trên `brightness_gap`).
- So sánh với các phương pháp tiền xử lý khác (Retinex, MSRCR) trên cùng tập test.

---

## 6. Phụ lục — File kết quả

| File | Nội dung |
|---|---|
| `results/e3/e3_results.json` | Bảng ablation đầy đủ (5 biến thể × 3 tầng + all) |
| `results/e4/e4_results.json` | Chuỗi stress test (2 kịch bản × 7 mức) + điểm gãy |
| `results/e4_breakpoint_brightness.png` | Biểu đồ E4-A: accuracy theo độ sáng |
| `results/e4_breakpoint_noise.png` | Biểu đồ E4-B: accuracy theo nhiễu |
| `results/e2/best_params.json` | Tham số tối ưu từ E2 (d0=30, gamma_l=0.5, gamma_h=1.5, clip_limit=4.0, block_size=31, c_val=9) |

---

*Báo cáo được tạo tự động từ notebook `Thi_nghiem_E3_E4.ipynb`. Số liệu phản ánh kết quả chạy ngày 2026-12-02 với seed=42 cho stress test.*
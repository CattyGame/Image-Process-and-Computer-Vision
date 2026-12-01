# Bản thảo TV4: Mục 6 (Phương pháp) + Kết quả E2 cho Mục 8

> Copy-paste vào báo cáo, thay đường dẫn ảnh cho khớp. Số liệu từ
> `results/e2/e2_scores.csv`, ảnh từ `results/e2/*.png` (chạy bằng
> `experiments/run_e2.py` trên tập Dev 8 ảnh, nhãn tại `data/dev_labels.csv`).

## Mục 6. Phương pháp — Pipeline đề xuất P

Pipeline gồm 4 bước trên vùng biển số đã crop (giả định thu hẹp: camera
tương đối chính diện, chi tiết tại Tuyên bố thách thức):

1. **Chuyển ảnh xám** (`cv2.cvtColor BGR2GRAY`).
2. **Lọc đồng hình — Homomorphic Filtering (Chương 2).** Theo mô hình
   tạo ảnh chiếu sáng–phản xạ `I(x,y) = L(x,y)·R(x,y)`, lấy logarit để
   đưa phép nhân về phép cộng `ln I = ln L + ln R`, biến đổi Fourier rồi
   nhân với bộ lọc thông cao Gauss
   `H = (γh−γl)·(1−exp(−c·D²/d0²)) + γl`. Thành phần `L` biến thiên chậm
   (tần số thấp) bị nén dải động — tức chênh sáng toàn cục được san phẳng;
   thành phần `R` chứa nét ký tự (tần số cao) được khuếch đại tương đối.
   Tham số: `d0` (tần số cắt), `γl=0.5`, `γh=1.5`.
3. **CLAHE (Chương 2).** Cân bằng histogram thích nghi trên từng ô 8×8
   với `clip_limit` giới hạn khuếch đại nhiễu: ký tự trong vùng bóng đổ
   được nâng tương phản cục bộ mà vùng đã đủ sáng không bị cháy.
4. **Phân ngưỡng thích nghi Gauss (Chương 4).** Mỗi pixel so với trung
   bình có trọng số Gauss của cửa sổ `block_size×block_size` trừ hằng số
   `C`: một ngưỡng toàn cục duy nhất (Otsu) không thể tồn tại khi nền
   sáng–tối chênh nhau mạnh trên cùng một biển số, nên ngưỡng phải là
   hàm của vị trí.

Thứ tự Homomorphic → CLAHE → Adaptive là có chủ đích: san phẳng chiếu
sáng toàn cục trước, rồi mới nâng tương phản cục bộ và tách ngưỡng theo
vùng. Cài đặt tại `src/proposed.py` (`homomorphic_filter`,
`run_proposed`); `run_proposed` trả về cả 4 ảnh trung gian
(gray/homomorphic/clahe/binary) phục vụ E2/E3.

## Kết quả E2 cho Mục 8 — Khảo sát tham số (trên tập Dev)

**Thiết lập.** Quét từng tham số chính (các tham số còn lại giữ ở giá trị
mặc định `d0=30, clip_limit=2.0, block_size=19`): `d0 ∈ {10, 30, 60}`,
`clip_limit ∈ {1.0, 2.0, 4.0}`, `block_size ∈ {11, 19, 31}` — mỗi tham số
3 giá trị, trên 8 ảnh Dev (không dùng tập Test). Thước đo không cần OCR:
`eta` = độ tách lớp Otsu (phương sai liên-lớp / phương sai tổng) của ảnh
sau CLAHE dưới mặt nạ adaptive — càng cao càng tốt; kèm `n_cc` (số thành
phần liên thông giống ký tự so với số ký tự ground truth) và `fg_ratio`
để kiểm tra tính ổn định.

**Kết quả (trung bình 8 ảnh Dev).**

| Tham số | Giá trị 1 (eta) | Giá trị 2 (eta) | Giá trị 3 (eta) | Nhận xét cơ chế |
|---|---|---|---|---|
| `d0` | 10 → 0.0827 | **30 → 0.0882** | 60 → 0.0860 | `d0` quá nhỏ: bộ lọc thông cao giữ lại cả biến thiên sáng → L chưa bị nén hết; `d0` quá lớn: cắt vào dải tần của nét ký tự → R bị suy hao. `d0=30` là điểm cân bằng. |
| `clip_limit` | 1.0 → 0.0684 | 2.0 → 0.0882 | **4.0 → 0.1099** | Tăng giới hạn khuếch đại tương phản cục bộ giúp ký tự vùng tối tách khỏi nền rõ hơn (xem ảnh so sánh). Đánh đổi: `fg_ratio` và `n_cc` tăng theo (nhiễu nền cũng bị khuếch đại — vd ảnh (8) `n_cc` 7→26), nhưng vùng ký tự vẫn tách tốt. |
| `block_size` | 11 → 0.0607 | 19 → 0.0882 | **31 → 0.1080** | Cửa sổ quá nhỏ (11) nhạy nhiễu cục bộ, nét ký tự bị vỡ vụn; cửa sổ lớn (31) ước lượng nền ổn định hơn, tiến gần ngưỡng toàn cục nhưng vẫn giữ tính thích nghi theo vùng. |

**Tham số chốt (trên Dev):** `d0=30, γl=0.5, γh=1.5, clip_limit=4.0,
tile 8×8, block_size=31, C=9` (lưu tại `results/e2/best_params.json`,
dùng cho E3/E4). Minh họa: dải 4 ảnh trung gian
(`strip_best_*.png`, vd ảnh (8): gray → homomorphic tối đều → clahe nổi
ký tự "59-F2 247.77" → binary tách sạch) và ảnh so sánh từng lần quét
(`sweep_<tham số>_<ảnh>.png`).

**Kết nối với dự đoán điểm gãy.** E2 cho thấy P phụ thuộc vào việc thông
tin `R` còn tồn tại sau bước chuẩn hóa: khi vùng chói bão hòa pixel hoặc
biên bóng quá sắc (tần số cao lọt qua bộ lọc), không bộ tham số nào cứu
được — đúng hai trường hợp đã dự đoán, chờ E4 kiểm chứng trên Test.

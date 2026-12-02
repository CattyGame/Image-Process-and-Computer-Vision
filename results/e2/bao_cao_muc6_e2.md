# Bản thảo TV4: Mục 6 (Phương pháp) + Kết quả E2 cho Mục 8

> Copy-paste vào báo cáo, thay đường dẫn ảnh cho khớp. Số liệu từ
> `results/e2/e2_scores.csv` (1926 dòng = 214 ảnh × 9 cấu hình), ảnh từ
> `results/e2/*.png` (chạy bằng `experiments/run_e2.py`; dữ liệu dựng bằng
> `experiments/prepare_dataset.py` từ archive Kaggle, dùng `data/metadata.csv`).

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
3. **CLAHE (Chương 2).** Cân bằng histogram thích nghi trên lưới 8×8 ô (không phải ô 8×8 pixel)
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

## Kết quả E2 cho Mục 8 — Khảo sát tham số (trên tập Dev biển Việt)

**Thiết lập.** Tập Dev: 214 ảnh biển số Việt Nam đã crop (từ bộ
Vietnamese License Plate OCR trên Kaggle, đối chiếu
`data/metadata.csv`), phủ 3 tầng sáng nhẹ/trung bình/nặng;
tập Test 32 ảnh tách riêng, không dùng. Quét từng tham số chính (các
tham số còn lại giữ mặc định `d0=30, clip_limit=2.0, block_size=19`):
`d0 ∈ {10, 30, 60}`, `clip_limit ∈ {1.0, 2.0, 4.0}`,
`block_size ∈ {11, 19, 31}` — mỗi tham số 3 giá trị. Thước đo không cần
OCR: `eta` = độ tách lớp Otsu (phương sai liên-lớp / phương sai tổng)
của ảnh sau CLAHE dưới mặt nạ adaptive — càng cao càng tốt; kèm `n_cc`
(số thành phần liên thông giống ký tự so với số ký tự ground truth) và
`fg_ratio` để kiểm tra tính ổn định.

**Kết quả (trung bình 214 ảnh Dev).**

| Tham số | Giá trị 1 (eta) | Giá trị 2 (eta) | Giá trị 3 (eta) | Nhận xét cơ chế |
|---|---|---|---|---|
| `d0` | **10 → 0.4440** | 30 → 0.3762 | 60 → 0.3706 | Ảnh crop nhỏ (~150×50) nên tần số cắt phải nhỏ tương ứng; `d0` lớn cắt vào dải tần của nét ký tự → R bị suy hao. Lưu ý: trên tập ảnh cũ (full-scene lớn) `d0=30` từng tốt nhất — chứng tỏ tham số phụ thuộc đặc tính dữ liệu, càng phải chốt trên đúng tập Dev sẽ triển khai. |
<<<<<<< HEAD
| `clip_limit` | 1.0 → 0.3659 | 2.0 → 0.3762 | **4.0 → 0.4138** | Tăng giới hạn khuếch đại tương phản cục bộ có thể tăng tương phản cục bộ; Eta tăng không chứng minh ký tự được tách đúng. Cần kiểm tra nhiễu và OCR. |
=======
| `clip_limit` | 1.0 → 0.3659 | 2.0 → 0.3762 | **4.0 → 0.4138** | Tăng giới hạn khuếch đại tương phản cục bộ giúp ký tự vùng tối tách khỏi nền rõ hơn (vd ảnh nhẹ `kaggle_dev_car_183.jpg`: eta 0.075 → 0.384 → 0.531, ký tự từ vỡ vụn thành liền nét — xem ảnh so sánh `sweep_clip_limit_*_car_183`). Đánh đổi: `fg_ratio` và `n_cc` tăng theo (nhiễu nền cũng bị khuếch đại), nhưng vùng ký tự vẫn tách tốt. Lưu ý: tác dụng của `clip_limit` phụ thuộc kích thước ảnh — với ảnh crop rất nhỏ (vd `car_200`: 53×142, mỗi ô CLAHE chỉ ~100 pixel nên histogram hiếm khi chạm ngưỡng cắt) thì 3 giá trị cho đầu ra gần như nhau; hiệu quả thể hiện rõ trên ảnh lớn hơn. |
>>>>>>> 39bf3ff (feat(tv4): them E2.ipynb, minh hoa clip bang car_183)
| `block_size` | 11 → 0.3390 | 19 → 0.3762 | **31 → 0.4044** | Cửa sổ quá nhỏ (11) nhạy nhiễu cục bộ, nét ký tự bị vỡ vụn; cửa sổ lớn (31) ước lượng nền ổn định hơn, tiến gần ngưỡng toàn cục nhưng vẫn giữ tính thích nghi theo vùng. |

**Tham số chốt (trên Dev):** `d0=10, γl=0.5, γh=1.5, clip_limit=4.0,
tile 8×8, block_size=31, C=9` (lưu tại `results/e2/best_params.json`,
dùng cho E3/E4). Minh họa (6 ảnh, 2 ảnh mỗi tầng sáng):
dải 4 ảnh trung gian (`strip_best_*.png`, vd ảnh nặng
`kaggle_dev_car_200.jpg`: gray → homomorphic tối đều → clahe nổi ký tự
"30F-729.28" → binary dùng cho đánh giá OCR; không mặc định tách sạch) và ảnh so sánh từng lần quét
(`sweep_<tham số>_<ảnh>.png`).

**Kết nối với dự đoán điểm gãy.** E2 cho thấy P phụ thuộc vào việc thông
tin `R` còn tồn tại sau bước chuẩn hóa: khi vùng chói bão hòa pixel hoặc
biên bóng quá sắc (tần số cao lọt qua bộ lọc), không bộ tham số nào cứu
được — đây là giả thuyết cơ chế, cần đối chiếu kết quả E4. Kết quả mới không chứng minh P có lợi thế nhất quán.

## Ghi chú tích hợp và giới hạn của E2

`load_dev()` đã chuyển sang `data/metadata.csv`, lọc `split=dev`, đọc `image_path`; xác nhận 214 ảnh (72/71/71), chạy P trên một ảnh thành công. `validate_e2` xác nhận `e2_scores.csv` bao phủ đúng 214 tên ảnh × 9 cấu hình. Các trị số Eta trong bảng giữ từ báo cáo TV4 đã cung cấp; cần đối chiếu trung bình trong CSV (được làm tròn 4 chữ số) và xác nhận nguồn chạy với TV4 trước nộp. Chưa có log chạy lại toàn bộ E2 trong phiên cập nhật này; không tuyên bố đã tái chạy nếu chưa thực hiện.

Các sweep độc lập giữ các tham số khác ở mặc định; việc ghép các giá trị Eta cao nhất không bảo đảm tổ hợp tối ưu. Eta là tỷ lệ phương sai liên lớp, không phải độ chính xác phân đoạn có GT hoặc CER. `n_cc` và `fg_ratio` là chẩn đoán phụ. Bộ tham số hiện tại được giữ nguyên cho E3/E4; P Full CER 87,50% trên Test, Baseline 41,80%. Vì vậy không thể dùng Eta để khẳng định chất lượng OCR. Khảo sát bổ sung trên 12 Dev sau khi xem Test không chứng minh normalization cải thiện đủ (CER P tốt nhất 84,38% so với Baseline 29,91%); không thay đổi P hoặc tham số. Hướng tiếp theo: tối ưu CER trên Dev, đánh giá tổ hợp và kiểm thử holdout mới. Không sử dụng số liệu Test để chốt tham số.

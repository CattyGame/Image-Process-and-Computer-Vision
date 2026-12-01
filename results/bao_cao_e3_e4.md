# BÁO CÁO THÍ NGHIỆM E3 & E4 — Kết quả trên dataset chung

**Dự án:** Nhận dạng biển số trong tình trạng ánh sáng không đều.  
**Phụ trách gốc:** TV5; TV3 hỗ trợ chuẩn hóa và chạy lại khi nhóm thay cấu trúc dataset.  
**Ngày cập nhật:** 02/12/2026.

Bản này thay số liệu cũ của notebook 90 ảnh bằng log chạy Windows trên 32 ảnh Test Kaggle (7 nhẹ, 13 trung bình, 12 nặng). Các kết quả cũ dùng OCR/dataset khác, không so sánh trực tiếp. P giữ nguyên thuật toán của TV4, với `d0=10, gamma_l=0.5, gamma_h=1.5, clip_limit=4.0, tile_grid_size=(8,8), block_size=31, c_val=9` lấy từ E2. E2 coverage kiểm tra đủ 214 ảnh × 9 cấu hình; không tune trên Test. Cùng `read_plate()` (Tesseract eng, PSM 7) và CER/CA/PA như E1. Không tính IoU do thiếu mask thật.

## 1. E3 — Ablation

| Biến thể | Homomorphic | CLAHE | Threshold |
|---|---|---|---|
| Baseline | Không | Không | Gaussian + Otsu |
| P_full | Có | Có | Adaptive |
| P_no_homo | Không | Có | Adaptive |
| P_no_clahe | Có | Không | Adaptive |
| P_otsu | Có | Có | Otsu trên ảnh sau CLAHE |

32 × 5 = 160 lượt. Baseline E3 khớp E1 từng ảnh (log PASS). Macro CER thấp hơn tốt hơn; CA theo vị trí, PA đúng toàn chuỗi. Macro và micro CER trùng trên Test vì GT dài 8 ký tự. Tổng hợp theo 32 ảnh, không trung bình đều ba tầng.

| Biến thể | CER nhẹ | CER trung bình | CER nặng | CER toàn Test | CA toàn Test | PA toàn Test | OCR rỗng |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 19,64% | 38,46% | 58,33% | 41,80% | 39,37% | 9,38% | 6/32 |
| P_full | 100,00% | 74,04% | 94,79% | 87,50% | 8,59% | 0% | 25/32 |
| P_no_homo | 60,71% | 82,69% | 88,54% | 80,08% | 11,36% | 6,25% | 23/32 |
| P_no_clahe | 78,57% | 92,31% | 85,42% | 86,72% | 10,85% | 3,13% | 23/32 |
| P_otsu | 71,43% | 85,58% | 79,17% | 80,08% | 14,06% | 6,25% | 23/32 |

![CER theo tầng](e3/ablation.png)

P Full kém Baseline 45,70 điểm phần trăm CER, không có biển đúng toàn bộ; 78,125% OCR rỗng. Bỏ Homomorphic giảm CER tổng 7,42 điểm, cải thiện ở nhẹ và nặng nhưng kém hơn P Full ở trung bình. Bỏ CLAHE giảm CER tổng 0,78 điểm; hiệu ứng khác nhau theo tầng, không đủ để kết luận CLAHE có lợi hoặc có hại phổ quát. Thay adaptive bằng Otsu giảm CER tổng 7,42 điểm, nhưng kém hơn P Full ở trung bình. Các ablation đo đóng góp có điều kiện theo tổ hợp tham số E2, không chứng minh một thành phần luôn tốt hơn. Không biến thể P nào vượt Baseline toàn Test.

![Ảnh đối chứng các biến thể](e3/comparison_example.png)

## 2. E4 — Stress test và điểm gãy

Sử dụng cùng 32 ảnh Test; biến đổi xác định theo vị trí, giữ nội dung, hình học, kích thước. Mỗi ảnh stress dùng chung cho Baseline, P Full và P No Homo. 17 mức × 32 ảnh × 3 phương pháp = 1.632 lượt (có các mức ảnh gốc lặp giữa hai trục). 

- Chói: `I'=clip(I*(1+G*M),0,255)`; M là Gaussian cục bộ ở gần phía phải giữa biển, G tăng. `saturated_fraction` là tỷ lệ pixel ảnh xám bằng 255, trung bình theo ảnh.
- Bóng: `I'=clip(I*(1-(1-d)*M),0,255)`, M là mặt nạ chuyển tiếp tuyến tính ở giữa ảnh; d giảm, bề rộng biên cố định 40 px.
- Biên bóng: giữ d=0,2, giảm bề rộng chuyển tiếp w từ 40 xuống 1 px. Mức đầu đã có bóng, không phải ảnh gốc.

Tiêu chí vận hành được cài trước lần chạy: mức lấy mẫu đầu tiên macro CER > 0,5 (không yêu cầu lỗi kéo dài). Đây là ngưỡng đề xuất cho phiên tích hợp, không phải giá trị dự đoán định lượng ban đầu hay bằng chứng đã được tất cả thành viên phê duyệt. Log chạy có `--confirm-protocol`; cần nhóm xác nhận tiêu chí này trong bản nộp.

### 2.1. Chói cục bộ (G)

| Mức | Baseline CER | P Full CER | P No Homo CER | Bão hòa |
|---:|---:|---:|---:|---:|
| 0,0 | 41,80% | 87,50% | 80,08% | 0,54% |
| 1,0 | 56,25% | 91,41% | 76,95% | 16,41% |
| 2,0 | 63,28% | 81,25% | 83,20% | 22,21% |
| 4,0 | 80,86% | 94,53% | 73,83% | 29,03% |
| 8,0 | 92,58% | 93,75% | 88,67% | 36,40% |
| 16,0 | 97,27% | 90,23% | 99,22% | 43,96% |

### 2.2. Độ sâu bóng (d)

| Mức | Baseline CER | P Full CER | P No Homo CER | Bão hòa |
|---:|---:|---:|---:|---:|
| 1,0 | 41,80% | 87,50% | 80,08% | 0,54% |
| 0,5 | 71,48% | 87,11% | 68,75% | 0,15% |
| 0,15 | 77,34% | 82,42% | 75,00% | 0,15% |
| 0,06 | 80,08% | 83,98% | 72,66% | 0,15% |
| 0,04 | 83,20% | 92,58% | 72,27% | 0,15% |
| 0,02 | 82,03% | 85,94% | 83,59% | 0,15% |

### 2.3. Độ rộng biên bóng (w, pixel)

| Mức | Baseline CER | P Full CER | P No Homo CER | Bão hòa |
|---:|---:|---:|---:|---:|
| 40,0 | 76,95% | 85,55% | 78,12% | 0,15% |
| 10,0 | 76,95% | 85,16% | 76,56% | 0,19% |
| 5,0 | 76,95% | 85,94% | 78,52% | 0,20% |
| 2,0 | 77,34% | 80,08% | 78,91% | 0,21% |
| 1,0 | 77,34% | 83,20% | 82,81% | 0,21% |

![Đường stress](e4/stress_curves.png)

| Trục | Baseline | P Full | P No Homo |
|---|---|---|---|
| Chói | G=1 (56,25%) | G=0 (87,50%), đã không đạt ở ảnh gốc | G=0 (80,08%), đã không đạt ở ảnh gốc |
| Bóng | d=0,5 (71,48%) | d=1 (87,50%), đã không đạt ở ảnh gốc | d=1 (80,08%), đã không đạt ở ảnh gốc |
| Biên bóng | w=40 (76,95%) | w=40 (85,55%) | w=40 (78,13%) |

Ở trục biên bóng, tất cả phương pháp vượt ngưỡng ngay mức đầu; không xác định được điểm gãy trước khoảng khảo sát. Với chói, tỷ lệ bão hòa tăng từ 0,54% ở G=0 đến 43,96% ở G=16. CER Baseline tăng từ 41,80% lên 97,27%. P Full CER không đơn điệu và đã cao từ đầu; ở G=16 thấp hơn Baseline nhưng vẫn 90,23%, không phải ưu thế sử dụng thực tế. Với bóng, P No Homo có CER thấp hơn P Full ở mọi mức d đã khảo sát; chưa chứng minh Homomorphic giúp OCR trong thiết lập này. Với biên bóng, CER dao động, không cho thấy một quy luật suy giảm đơn điệu do w. Do đó bằng chứng về bão hòa phù hợp một phần với dự đoán mất thông tin; chưa kiểm chứng định lượng được điểm gãy riêng của P vì P đã thất bại theo tiêu chí ở mức đầu. Không kết luận xác nhận đầy đủ giả thuyết ban đầu.

![Ví dụ stress mạnh](e4/stress_example.png)

## 3. Phân tích lỗi và khảo sát bổ sung

Sau khi quan sát kết quả Test, thực hiện chẩn đoán **chỉ trên Dev**, giữ nguyên P chính thức. Trên 6 ảnh Dev, độ lệch chuẩn ảnh sau Homomorphic giảm khoảng 82–90%; lượng tử hóa có thể làm mất chi tiết, nhưng chưa chứng minh đây là nguyên nhân duy nhất. Ví dụ car_73 OCR đúng ở Homomorphic/CLAHE, rỗng sau adaptive và Otsu trên CLAHE. Điều này cho thấy nhị phân hóa cũng là khâu cần kiểm tra. Trên 12 ảnh Dev (4 mỗi tầng), khảo sát normalization bật/tắt, block 15/31, C=3/9: 108 lượt gồm Baseline và 8 cấu hình P. Baseline CER 29,91%, P hiện tại 87,50%, P tốt nhất trong dải 84,38% (norm bật, block=31, C=9). Không áp dụng normalization; không thay đổi P hay chọn tham số từ Test. Mẫu nhỏ, thử nghiệm sau khi đã xem Test; nếu phát triển tiếp cần holdout mới.

Eta được tối ưu ở E2 phản ánh độ tách lớp, chưa bảo đảm hình dạng ký tự phù hợp OCR. Không có GT mask nên không thể kết luận trực tiếp IoU hay chất lượng phân đoạn. Chỉ số D là proxy; mẫu nhỏ, ảnh crop biển một dòng, điều kiện chụp không kiểm soát hoàn toàn. Stress nhân tạo không thay thế ảnh thực. Không có kiểm định thống kê nên không khẳng định khác biệt có ý nghĩa thống kê.

## 4. Kết luận

P hiện tại không vượt Baseline trong E3 và không đạt ngưỡng CER 50% ngay từ ảnh gốc ở hai trục E4. Kết quả âm giúp nhận diện giới hạn của mô hình và tiêu chí chọn tham số. Hướng tiếp theo: điều tra lỗi nhị phân hóa, khảo sát CER trên Dev, chọn tổ hợp tham số và đánh giá độc lập; bổ sung GT mask nếu cần đánh giá phân đoạn. Không thay đổi giả thuyết ban đầu sau khi xem kết quả.

## 5. File và tái lập

- `results/e3/details.csv` (160 dòng), `summary.csv`, `run_info.json`.
- `results/e4/details.csv` (1.632 dòng), `summary.csv` (51 dòng), `summary_by_level.csv`, `breakpoint.json`, `run_info.json`.
- Biểu đồ và ảnh minh chứng tái tạo bằng CLI; ảnh chứa biển số giữ local nếu chưa xác minh quyền phân phối.
- `python experiments/run_e3_e4.py --confirm-protocol --only e3` và tương tự `--only e4`; sao lưu trước khi chạy lại.
- Notebook `experiments/e3_e4.ipynb` gọi cùng core; CLI Windows đã chạy thành công, Run All notebook chưa xác nhận.

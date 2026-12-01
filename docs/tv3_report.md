# Mục 3. Công trình liên quan

Otsu [1] đề xuất chọn ngưỡng toàn cục bằng cách tối đa hóa phương sai giữa hai lớp pixel. Phương pháp không cần đặt ngưỡng bằng tay và được chọn làm baseline. Tuy nhiên, khi độ sáng thay đổi theo vị trí, một ngưỡng chung có thể không phân biệt được ký tự với nền ở mọi vùng.

Sauvola và Pietikäinen [2] đề xuất nhị phân hóa tài liệu bằng ngưỡng thay đổi theo thống kê cục bộ. Công trình cho thấy hướng tiếp cận khác với ngưỡng toàn cục, liên quan đến ý tưởng phân ngưỡng thích nghi của nhóm. Nhóm không sử dụng trực tiếp công thức Sauvola trong baseline.

Anagnostopoulos và cộng sự [3] tổng quan nhận dạng biển số từ ảnh và video, bao gồm định vị biển số, tách ký tự và nhận dạng. Điều kiện chiếu sáng và góc nhìn là những yếu tố cần xét khi đánh giá. Trong đề tài này, nhóm tập trung vào ảnh vùng biển số và thách thức ánh sáng không đều, thay vì xây dựng hệ thống định vị biển số hoàn chỉnh.

[1] N. Otsu, “A Threshold Selection Method from Gray-Level Histograms,” IEEE Trans. Syst., Man, Cybern., vol. 9, no. 1, pp. 62–66, 1979, doi: 10.1109/TSMC.1979.4310076.

[2] J. Sauvola and M. Pietikäinen, “Adaptive document image binarization,” Pattern Recognition, vol. 33, no. 2, pp. 225–236, 2000, doi: 10.1016/S0031-3203(99)00055-2.

[3] C.-N. E. Anagnostopoulos et al., “License Plate Recognition From Still Images and Video Sequences: A Survey,” IEEE Trans. Intell. Transp. Syst., vol. 9, no. 3, pp. 377–391, 2008, doi: 10.1109/TITS.2008.922938.
# Mục 4. Phân tích thách thức – Thực nghiệm E1

## 4.1. Phương pháp Baseline

Phương pháp Baseline gồm các bước:

1. Chuyển ảnh màu sang ảnh xám (Grayscale).
2. Giảm nhiễu bằng Gaussian Blur với kernel 5×5.
3. Phân ngưỡng toàn cục bằng Otsu Thresholding.
4. Nhận dạng ký tự bằng Tesseract OCR.

Otsu lựa chọn ngưỡng T bằng cách tối đa hóa phương sai giữa hai lớp pixel. Ngưỡng được tính riêng cho từng ảnh nhưng áp dụng chung cho toàn bộ pixel trong ảnh đó.

Gaussian Blur giúp giảm nhiễu trước khi phân ngưỡng nhưng không có khả năng bù ánh sáng không đồng đều.

## 4.2. Phân tích hạn chế của Baseline

Trong điều kiện ánh sáng đồng đều, cường độ sáng của ký tự và nền biển số thường có sự khác biệt rõ ràng. Do đó, phương pháp Otsu có thể phân chia tương đối tốt hai nhóm pixel.

Tuy nhiên, khi biển số xuất hiện bóng đổ hoặc phản sáng, phân bố cường độ sáng giữa ký tự và nền có thể chồng lấn. Việc sử dụng một ngưỡng chung có thể dẫn đến mất nét ký tự, dính ký tự vào nền hoặc tạo ra các vùng đen trắng lớn trên ảnh nhị phân.

Giả thuyết của thực nghiệm E1 là độ chính xác nhận dạng của Baseline có xu hướng giảm khi mức độ ánh sáng không đều tăng lên.

## 4.3. Dữ liệu thực nghiệm

Nguồn dữ liệu: Vietnamese License Plate OCR.

Link: https://www.kaggle.com/datasets/wirqhuy/vietnamese-license-plate-ocr

Các ảnh biển số đã được crop và có Ground Truth đi kèm. Để hạn chế ảnh hưởng của các yếu tố khác, thực nghiệm lựa chọn ảnh thuộc nhóm car_, có chiều cao tối thiểu 25 pixel, tỷ lệ chiều rộng trên chiều cao từ 2,3 đến 6 và sử dụng các ký tự tương thích với OCR.

Các ảnh đã qua bộ lọc được lấy từ train gốc cho Dev và validation gốc cho Test. Dataset dùng chung do nhóm chuẩn hóa, quản lý tại `data/metadata.csv`; TV3 sử dụng dataset này để đánh giá Baseline.

Sau quá trình lọc dữ liệu và loại trùng SHA-256 (trong từng split), đồng thời loại Test có hash hoặc nhãn trùng Dev, số lượng ảnh được sử dụng như sau:

| Tầng ánh sáng | Dev | Test |
|---|---:|---:|
| Nhẹ | 72 | 7 |
| Trung bình | 71 | 13 |
| Nặng | 71 | 12 |
| Tổng | 214 | 32 |

Tập đánh giá không được sử dụng để lựa chọn tham số của Baseline.

## 4.4. Tiêu chí phân tầng ánh sáng

Ảnh biển số được chuyển sang ảnh xám và chia thành lưới 3×3. Sau đó, tính cường độ sáng trung bình của từng vùng.

Mức độ không đồng đều được ước lượng bằng độ chênh lệch giữa giá trị trung bình lớn nhất và nhỏ nhất trong chín vùng:

D = max(mu1, ..., mu9) - min(mu1, ..., mu9)

Hai ngưỡng phân tầng được xác định từ phân vị 1/3 và 2/3 của tập Dev.

| Tầng | Điều kiện |
|---|---|
| Nhẹ | D ≤ 66,003795 |
| Trung bình | 66,003795 < D ≤ 90,802648 |
| Nặng | D > 90,802648 |

Chỉ số D được sử dụng để ước lượng sự chênh lệch cường độ sáng trong vùng biển số. Chỉ số này vẫn có thể chịu ảnh hưởng của nét chữ, viền biển số và góc chụp.

## 4.5. Thước đo và giao thức đánh giá

- CER = khoảng cách Levenshtein (số thao tác thêm, xóa, thay thế tối thiểu) / độ dài Ground Truth. Macro CER là trung bình CER từng ảnh; micro CER là tổng số lỗi chia tổng số ký tự GT. CER có thể lớn hơn 1 nếu OCR thêm nhiều ký tự.
- Character Accuracy (CA) = số ký tự khớp theo vị trí / max(độ dài dự đoán, độ dài GT). Chỉ số này nhạy với lỗi chèn/xóa; không đồng nhất với 1 − CER.
- Plate Accuracy (PA) = tỷ lệ dự đoán khớp hoàn toàn GT.

Chuỗi được chuẩn hóa thành A–Z, 0–9. Dùng cùng `read_plate()` của `src/baseline.py`, Tesseract `eng`, PSM 7 cho biển một dòng. OCR được giữ cố định giữa các phương pháp; đây là đánh giá toàn pipeline tiền xử lý + OCR, không phải đánh giá trực tiếp mask ký tự. Không tính IoU do thiếu GT mask. Môi trường tham chiếu: Windows, Tesseract 5.4.0.20240606; xem `results/e1/run_info.json` để biết phiên bản thư viện và hash manifest. 

## 4.6. Kết quả chính thức E1

| Tầng | n | Lỗi / ký tự GT | Macro CER | CA | PA |
|---|---:|---:|---:|---:|---:|
| Nhẹ | 7 | 11/56 | 19,64% | 56,55% | 14,29% |
| Trung bình | 13 | 40/104 | 38,46% | 47,33% | 7,69% |
| Nặng | 12 | 56/96 | 58,33% | 20,72% | 8,33% |
| Toàn Test | 32 | 107/256 | 41,80% | 39,37% | 9,38% |

CER tăng 38,69 điểm phần trăm từ nhẹ đến nặng, trong khi CA giảm 35,83 điểm phần trăm. PA không đơn điệu: mỗi tầng chỉ có một ảnh đúng hoàn toàn. Tất cả GT Test dài 8 ký tự nên macro và micro CER trùng nhau. Trung bình toàn Test được tính theo ảnh, không phải trung bình đều ba tầng.

### Đối chứng các bước tiền xử lý

| Tầng | Grayscale + OCR (CER) | Gaussian + OCR (CER) | Gaussian + Otsu + OCR (CER) |
|---|---:|---:|---:|
| Nhẹ | 10,71% | 14,29% | 19,64% |
| Trung bình | 74,04% | 53,85% | 38,46% |
| Nặng | 80,21% | 56,25% | 58,33% |

96 lượt đánh giá trên cùng 32 ảnh. Otsu giúp giảm CER so với Gaussian ở tầng trung bình, nhưng làm tăng CER ở hai tầng còn lại. Tesseract có tiền xử lý riêng, nên đối chứng này phản ánh hiệu quả đầu vào OCR chứ không tách riêng chất lượng phân đoạn. Không khẳng định Otsu là nguyên nhân duy nhất của lỗi.

## 4.7. Ba trường hợp thất bại

Ba ảnh minh chứng thuộc tầng nặng. Thông tin ảnh và dự đoán dưới đây đã được ghi nhận trong báo cáo E1 trước refactor; đối chiếu `results/e1/details.csv` và hình mới trên máy trước khi đưa vào bản nộp. Không dùng ảnh kết quả cũ đã loại bỏ.

| Ảnh | GT | OCR Baseline | Otsu | CER | CA |
|---|---|---|---:|---:|---:|
| car_8 | 30E97662 | 3097562 | 109 | 25% | 37,5% |
| car_570 | 30G27838 | Rỗng | 73 | 100% | 0% |
| car_84 | 30F26449 | Rỗng | 127 | 100% | 0% |

### car_8 — vùng sáng và tối không đồng nhất

![Các bước E1 car_8](../results/e1/failure_cases/kaggle_test_car_8.png)

Ảnh 199×75, D = 103,89. Bóng và ánh sáng màu có thể làm nét chữ hòa vào nền ở một số vị trí. OCR sai và thiếu ký tự. Góc nghiêng, màu sắc và biên ảnh cũng có thể góp phần.

### car_570 — chênh lệch sáng giữa hai phía

![Các bước E1 car_570](../results/e1/failure_cases/kaggle_test_car_570.png)

Ảnh 277×95, D = 97,59. Một ngưỡng toàn cục khó phân biệt nền và chữ ở những vùng có mức sáng khác nhau. OCR rỗng; không suy ra lỗi chỉ do ánh sáng.

### car_84 — bóng đổ trên vùng biển số

![Các bước E1 car_84](../results/e1/failure_cases/kaggle_test_car_84.png)

Ảnh 556×136, D = 108,52. Độ phân giải cao không bảo đảm OCR thành công. Vùng bóng, viền và góc nhìn đều cần được xét.

## 4.8. Kiểm chứng có kiểm soát trên Dev

Chọn 4 ảnh mỗi tầng theo thứ tự tên file, tổng 12 ảnh Dev; giữ nội dung, kích thước, góc chụp và tạo bóng bổ sung theo chiều ngang. Mô hình `I_alpha(x,y)=I(x,y)*(1-alpha*M(x))`, với `M` giảm tuyến tính từ 1 ở mép trái đến 0 ở mép phải; alpha tăng thì vùng trái tối hơn. Không dùng dữ liệu mô phỏng này thay cho Test thực tế.

| Alpha | n | Macro CER | Micro CER | CA | PA |
|---:|---:|---:|---:|---:|---:|
| 0,0 | 12 | 44,20% | 45,16% | 49,85% | 25,00% |
| 0,2 | 12 | 61,16% | 61,29% | 29,76% | 8,33% |
| 0,4 | 12 | 56,25% | 56,99% | 34,82% | 16,67% |
| 0,6 | 12 | 75,60% | 75,27% | 19,54% | 0% |

48 lượt đánh giá. CER có xu hướng tăng (không đơn điệu) khi bóng mạnh hơn; alpha 0,6 cao hơn alpha 0 khoảng 31,40 điểm phần trăm. Đây là bằng chứng bổ sung về tác động của biến đổi chiếu sáng không gian trong điều kiện mô phỏng; không phải chứng minh mọi lỗi trên ảnh thực đều do ánh sáng.

## 4.9. Hạn chế và kết luận

Số mẫu nhỏ và lệch tầng; D chỉ là proxy chịu ảnh hưởng của chữ, viền, góc chụp; chưa loại hết ảnh gần trùng và có hai ảnh Test cùng GT. Chưa xác minh đầy đủ giấy phép và điều kiện chụp; chưa có GT mask. E1 tập trung ảnh crop biển một dòng, không đánh giá khâu định vị. Các biến đổi Dev không phản ánh mọi dạng ánh sáng thực. Kết quả ủng hộ xu hướng suy giảm của Baseline, nhưng chưa xác lập quan hệ nhân quả riêng cho Otsu. E3/E4 đánh giá tiếp P với cùng dataset và OCR; không suy ra ưu thế P từ E1.

Nguồn số liệu: `results/e1/summary.csv`, `comparison_summary.csv`, `controlled_summary.csv`, `details.csv` và `run_info.json`. Ảnh minh chứng được tái tạo cục bộ bằng `python experiments/run_e1.py` nếu không có trong Git.

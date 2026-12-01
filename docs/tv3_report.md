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

Tập train gốc được sử dụng làm tập phát triển. Tập validation gốc được sử dụng làm tập đánh giá.

Sau quá trình lọc dữ liệu và kiểm tra trùng lặp, số lượng ảnh được sử dụng như sau:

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

## 4.5. Thước đo đánh giá

Thực nghiệm sử dụng hai chỉ số chính của nhóm:

- Character Accuracy: Tỷ lệ số ký tự khớp theo vị trí trên độ dài lớn nhất giữa chuỗi dự đoán và Ground Truth.
- Plate Accuracy: Tỷ lệ biển số được nhận dạng chính xác toàn bộ ký tự.

Các chuỗi ký tự được chuẩn hóa bằng cách loại bỏ khoảng trắng, dấu phân cách và chuyển chữ cái thành chữ in hoa trước khi so sánh.

Character Accuracy theo vị trí có hạn chế khi OCR nhận dạng thừa hoặc thiếu ký tự, vì các ký tự phía sau có thể bị lệch vị trí.

## 4.6. Kết quả thực nghiệm E1

Thực nghiệm được chạy trên máy cá nhân với môi trường Windows, Python, OpenCV và Tesseract OCR.

Toàn bộ 32 ảnh trong tập đánh giá được xử lý thành công và có Ground Truth.

| Tầng ánh sáng | Số ảnh | Character Accuracy | Plate Accuracy |
|---|---:|---:|---:|
| Nhẹ | 7 | 56,55% | 14,29% |
| Trung bình | 13 | 47,33% | 7,69% |
| Nặng | 12 | 20,72% | 8,33% |

Character Accuracy giảm từ 56,55% ở tầng nhẹ xuống 47,33% ở tầng trung bình và 20,72% ở tầng nặng.

Mức suy giảm từ tầng nhẹ đến tầng nặng là khoảng 35,83 điểm phần trăm.

Kết quả phù hợp với giả thuyết ban đầu về hạn chế của phương pháp Baseline trong điều kiện ánh sáng không đều.

Plate Accuracy không giảm liên tục giữa các tầng. Nguyên nhân có thể liên quan đến số lượng mẫu, chất lượng ảnh và khả năng nhận dạng của OCR.

## 4.7. Phân tích các trường hợp thất bại

Dựa trên kết quả thực nghiệm E1, lựa chọn ba ảnh thuộc tầng ánh sáng nặng để phân tích hạn chế của phương pháp Baseline.

| Ảnh | Ground Truth | Kết quả OCR | Ngưỡng Otsu | Character Accuracy |
|---|---|---|---:|---:|
| car_8 | 30E97662 | 3097562 | 109 | 37,5% |
| car_570 | 30G27838 | Rỗng | 73 | 0% |
| car_84 | 30F26449 | Rỗng | 127 | 0% |

### Trường hợp 1: car_8

![Kết quả xử lý car_8](../results/e1_kaggle/kaggle_test_car_8_1.png)

- Kích thước ảnh: 199×75 pixel.
- Độ chênh lệch ánh sáng: 103,89.
- Ngưỡng Otsu: 109.
- Ground Truth: 30E97662.
- Kết quả OCR: 3097562.
- Character Accuracy: 37,5%.

Ảnh có sự khác biệt giữa vùng chiếu sáng màu xanh và vùng tối trên biển số. Việc sử dụng một ngưỡng chung có thể khiến một số nét ký tự bị phân loại nhầm thành nền.

Kết quả OCR nhận dạng sai và thiếu ký tự so với Ground Truth. Ngoài ánh sáng không đều, màu sắc và góc nghiêng của biển số cũng có thể ảnh hưởng đến kết quả.

### Trường hợp 2: car_570

![Kết quả xử lý car_570](../results/e1_kaggle/kaggle_test_car_570_1.png)

- Kích thước ảnh: 277×95 pixel.
- Độ chênh lệch ánh sáng: 97,59.
- Ngưỡng Otsu: 73.
- Ground Truth: 30G27838.
- Kết quả OCR: Không nhận dạng được ký tự.
- Character Accuracy: 0%.

Ảnh có vùng bên trái tối hơn vùng bên phải. Sự chênh lệch cường độ sáng khiến việc sử dụng ngưỡng toàn cục trở nên khó khăn do ký tự và nền ở các vùng khác nhau có thể có mức xám tương đương.

Sau quá trình xử lý, OCR không trả về ký tự nào. Đây là một trường hợp Baseline thất bại hoàn toàn trong việc nhận dạng biển số.

### Trường hợp 3: car_84

![Kết quả xử lý car_84](../results/e1_kaggle/kaggle_test_car_84_1.png)

- Kích thước ảnh: 556×136 pixel.
- Độ chênh lệch ánh sáng: 108,52.
- Ngưỡng Otsu: 127.
- Ground Truth: 30F26449.
- Kết quả OCR: Không nhận dạng được ký tự.
- Character Accuracy: 0%.

Ảnh xuất hiện bóng tối ở phần trên và vùng sáng hơn ở phần dưới biển số. Mặc dù ảnh có độ phân giải tương đối cao, phương pháp Baseline vẫn không nhận dạng được ký tự.

Kết quả cho thấy độ phân giải cao không đảm bảo khả năng nhận dạng tốt khi cường độ sáng phân bố không đồng đều. Tuy nhiên, góc nhìn và viền biển số cũng có thể ảnh hưởng đến kết quả.

### Nhận xét chung

Cả ba trường hợp đều thuộc tầng ánh sáng nặng và có Plate Accuracy bằng 0%.

Kết quả phù hợp với hạn chế lý thuyết của Otsu Thresholding khi sử dụng một ngưỡng toàn cục trên ảnh có sự chênh lệch cường độ sáng lớn.

Tuy nhiên, không thể khẳng định ánh sáng không đều là nguyên nhân duy nhất gây thất bại vì các yếu tố như góc chụp, viền biển số và khả năng nhận dạng của OCR chưa được kiểm soát hoàn toàn.
## 4.8. Thực nghiệm bổ sung

Để kiểm tra riêng ảnh hưởng của ánh sáng, nhóm thực hiện thêm phép biến đổi độ sáng trên cùng vùng biển số, giữ nguyên góc nhìn, kích thước và nội dung ký tự.

Độ sáng được giảm dần từ trái sang phải với các mức 0%, 30%, 60% và 80%.

Kết quả chạy thử trên 8 vùng biển số thuộc dữ liệu phát triển ban đầu:

| Mức giảm sáng | Character Accuracy |
|---|---:|
| 0% | 19,06% |
| 30% | 12,50% |
| 60% | 30,94% |
| 80% | 18,44% |

Kết quả không giảm liên tục theo mức biến đổi ánh sáng. Điều này cho thấy kết quả nhận dạng còn chịu ảnh hưởng của những yếu tố khác ngoài ánh sáng.

Đây là thực nghiệm bổ sung đã chạy trước đó trên dữ liệu phát triển ban đầu, không thuộc tập Test Kaggle và không thay thế kết quả E1.

## 4.9. Hạn chế và kết luận

Kết quả E1 cho thấy Character Accuracy của Baseline có xu hướng giảm khi mức độ ánh sáng không đều tăng lên. Kết quả này phù hợp với hạn chế của phương pháp Otsu khi sử dụng một ngưỡng toàn cục.

Tuy nhiên, thực nghiệm vẫn còn một số hạn chế:

- Số lượng ảnh giữa các tầng chưa đồng đều.
- Độ phân giải và góc chụp chưa được kiểm soát hoàn toàn.
- Chỉ số phân tầng có thể chịu ảnh hưởng của nét chữ và viền biển số.
- Chưa loại bỏ hoàn toàn các ảnh gần trùng.
- Hai ảnh Test có cùng nội dung biển số, do đó kết quả được tính theo ảnh.
- Chưa xác minh đầy đủ nguồn chụp và giấy phép sử dụng dataset.

Kết quả cung cấp bằng chứng về xu hướng suy giảm khả năng nhận dạng của Baseline, nhưng chưa đủ để khẳng định ánh sáng là nguyên nhân duy nhất gây ra lỗi.

Từ đó, nhóm có cơ sở để tiếp tục đánh giá phương pháp đề xuất sử dụng Homomorphic Filtering, CLAHE và Adaptive Thresholding trên cùng tập dữ liệu và thước đo.


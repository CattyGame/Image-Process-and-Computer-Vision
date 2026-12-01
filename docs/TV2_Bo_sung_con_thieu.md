# Phần còn thiếu của TV2 trước E1 chính thức

## Nguồn dữ liệu tham khảo (chưa tải hoặc sử dụng)
- UFPR-ALPR: https://github.com/raysonlaroca/ufpr-alpr-dataset ; ảnh thực tế có nhãn và tọa độ. Cần làm theo điều kiện cấp quyền của tác giả. Biển số Latin phù hợp hơn với whitelist OCR hiện tại.
- CCPD: https://github.com/detectRecog/CCPD ; có nhãn và tọa độ, nhưng ký tự Trung Quốc không tương thích whitelist. Không dùng trực tiếp cho kết quả chính thức hiện tại.
- Không thể truy cập máy chủ tải ảnh từ môi trường chạy; không có ảnh mới được đưa vào gói.

## Cách bổ sung nhanh
1. Dùng ảnh tự chụp hoặc ảnh mới có quyền sử dụng và nhãn đọc được. Giữ cùng kiểu biển, độ phân giải/góc chụp gần tương đương giữa ba tầng; tránh biển đã dùng Pilot/Dev. Nếu tự chụp cùng biển ở 3 điều kiện, giữ toàn bộ nhóm ảnh đó trong Test, không chia sang Dev. Ghi thông tin người thu thập, điều kiện chụp và quyền sử dụng. Chỉ dùng ảnh thật cho E1 chính thức.
2. Lưu ảnh vào data/test/nhe, data/test/trung_binh, data/test/nang. Không sửa ảnh để tạo tầng E1.
3. Thêm bản ghi vào metadata.xlsx đúng schema hiện tại: filename, split=test, illumination_level (nhẹ/trung bình/nặng), ground_truth, source (URL hoặc 'Tự chụp: ...'), notes. Ghi giấy phép và người xác nhận trong notes. Kiểm tra và sửa các bản ghi test cũ không hợp lệ; không tự đặt nhãn cho biển lóa không đọc được.
4. Bổ sung tọa độ tương đối vào experiments/e1_samples.csv; kiểm tra crop không mất nét hoặc vùng bóng. Cố định tiêu chí tầng trước khi chạy OCR; ghi trong light_stratification.txt. Gap 3x3 chỉ là chỉ số mô tả, không tự động phản ánh C.
5. Chạy python experiments/check_test_data.py. Kiểm tra thủ công nguồn, nhãn, ảnh gần trùng, yếu tố gây nhiễu và lịch sử dùng dữ liệu. Thống nhất OCR/metrics với TV4/TV5.
6. Chạy python experiments/run_e1.py; cập nhật notebook, report, log với kết quả thực tế. Không chỉnh baseline dựa vào Test.

## Hiện trạng
- Không xác minh được URL/giấy phép cho 12 ảnh cũ từ tên file. Không thể xác nhận nhãn bị lóa hoặc thay nhóm ký xác nhận.
- Tất cả ảnh draft từng dùng Pilot; không gọi là Test độc lập.
- Bộ draft đã chạy lại và Notebook đã thực thi. Kết quả chính thức vẫn chưa có. CER bổ sung không thay metric nhóm.

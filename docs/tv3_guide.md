# TV3 — Hướng dẫn Baseline và E1

## Điều kiện chạy

Làm việc ở root branch `project-bien-so-xe`. Cài Python, thư viện `requirements.txt` và Tesseract OCR có `eng` trong PATH. Kiểm tra `tesseract --version`, `tesseract --list-langs`. Dataset 214 Dev / 32 Test, xem `data/README.md`. Nếu thiếu ảnh, dùng `python experiments/prepare_dataset.py <duong-dan-archive.zip>`; chạy ở bản sao nếu cần giữ manifest hiện tại.

## Chạy và kiểm tra

```powershell
python -m unittest discover -s tests
python experiments/run_e1.py
```

Hoặc mở `experiments/e1.ipynb`, chọn kernel đúng `.venv`, chạy từ root hoặc thư mục experiments. Notebook và CLI dùng `e1_core.py`; chạy lại có thể ghi đè kết quả, cần sao lưu nếu giữ lần trước. CLI đã chạy trên Windows; notebook Run All trên môi trường hiện tại chưa được xác nhận.

`load_dataset()` kiểm tra số ảnh, phân tầng, nhãn, trùng giữa split; `load_image()` đối chiếu SHA-256. Baseline: gray → Gaussian 5×5 → Otsu → OCR `read_plate()`. `score()` gọi CER và CA từ `src/metrics.py`, PA là trung bình exact match. 32 ảnh Test × 3 đầu vào OCR = 96 lượt; 12 ảnh Dev × 4 alpha = 48 lượt. Không dùng kết quả Test để chọn tham số.

| File trong results/e1 | Ý nghĩa |
|---|---|
| details.csv | 32 dòng Baseline |
| summary.csv | CER, CA, PA theo 3 tầng |
| comparison.csv | 96 dòng đối chứng |
| comparison_summary.csv | 9 nhóm tầng/phương pháp |
| controlled_lighting.csv | 48 dòng kiểm chứng Dev |
| controlled_summary.csv | 4 mức alpha |
| run_info.json | Môi trường, hash manifest, cấu hình OCR |
| failure_cases/ | 3 hình minh chứng tái tạo cục bộ |

Kỳ vọng trên Windows đã chạy: macro CER nhẹ 19,64%, trung bình 38,46%, nặng 58,33%; toàn Test 41,80%. Không buộc phiên bản OCR khác phải cho kết quả y hệt; dùng cùng môi trường khi đối chiếu E1–E3.

## Bàn giao

Đọc `baseline.py`, `metrics.py`, `e1_core.py`; giải thích ngưỡng Otsu, CER và hạn chế của chỉ số D. Báo cáo `docs/tv3_report.md`. Không đưa ảnh gốc/ảnh trung gian lên repo khi quyền phân phối chưa được xác minh. Dữ liệu Dev và Test không được thay đổi để cải thiện kết quả. Các chế độ pilot/draft/kaggle cũ đã được thay thế, không sử dụng lại.

"""
Script chạy 4 thí nghiệm bắt buộc (E1 - E4) cho bài tập lớn.
Thành viên 3, 4, 5 sẽ bổ sung dữ liệu từ thư mục data/test/ và data/dev/.
"""

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.baseline import run_baseline
from src.proposed import run_proposed


def main():
    print("=== Project: Doc bien so xe trong tinh trang anh sang khong deu ===")
    print("Cac buoc can hoan thien:")
    print("  - E1: Chay run_baseline() tren data/test/{nhe, trung_binh, nang}")
    print("  - E2: Khao sat tham so (d0, clip_limit, block_size) tren data/dev/")
    print("  - E3: Ablation (tat use_homomorphic / use_clahe) trong run_proposed()")
    print("  - E4: Tang cuong do C den khi phuong phap ngung hoat dong")


if __name__ == "__main__":
    main()

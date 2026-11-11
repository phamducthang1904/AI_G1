"""Hằng số dùng chung cho cả nhóm. Sửa ở đây, không rải số 'cứng' trong code."""

# Bàn đối chứng 3x3 (3 quân thắng)
SMALL_SIZE, SMALL_WIN = 3, 3

# Bàn chính: 5 quân liên tiếp. TODO: chốt ở buổi họp 09/11 (gợi ý 9 hoặc 15)
MAIN_SIZE, MAIN_WIN = 9, 5

# Thí nghiệm MCTS (đề bài + lộ trình)
C_VALUES = [0.5, 1.0, 1.4, 2.0]
ITERATIONS = [100, 500, 1000, 2000, 5000]
N_GAMES = 50          # tối thiểu mỗi cấu hình
SEED = 42

RESULTS_CSV_DIR = "results/csv"
RESULTS_FIG_DIR = "results/figures"

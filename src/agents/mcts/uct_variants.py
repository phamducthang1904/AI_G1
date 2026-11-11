"""[A/B] Bonus: biến thể UCT. Mỗi hàm tính điểm chọn con, có thể cắm vào MCTSAgent.uct_value."""
import math


def uct_standard(child, parent_N, c):
    raise NotImplementedError


def uct_no_sqrt(child, parent_N, c):           # bỏ căn
    raise NotImplementedError


def uct_no_ln(child, parent_N, c):             # bỏ ln
    raise NotImplementedError


def ucb1_tuned(child, parent_N, c):            # [B] cải tiến
    raise NotImplementedError


def uct_decaying_c(child, parent_N, c, t, T):  # c giảm theo thời gian
    raise NotImplementedError

"""[A/B] Các công thức chấm điểm nút con trong UCT."""
import math

from .mcts import MCTSAgent


def uct_standard(child, parent_N, c):
    """Tính W/N + c * sqrt(ln(N_cha) / N)."""
    if child.N == 0:
        return math.inf
    return child.win_rate() + c * math.sqrt(math.log(parent_N) / child.N)


def uct_no_sqrt(child, parent_N, c):
    """Bỏ căn bậc hai khỏi phần thưởng khám phá."""
    if child.N == 0:
        return math.inf
    return child.win_rate() + c * (math.log(parent_N) / child.N)


def uct_no_ln(child, parent_N, c):
    """Dùng N_cha trực tiếp thay cho ln(N_cha)."""
    if child.N == 0:
        return math.inf
    return child.win_rate() + c * math.sqrt(parent_N / child.N)


def ucb1_tuned(child, parent_N, c):            # [B] cải tiến
    raise NotImplementedError


def uct_decaying_c(child, parent_N, c, t, T):
    """Giảm c tuyến tính theo chỉ số vòng t, từ 0 đến T - 1."""
    current_c = c * (1 - t / max(T - 1, 1))
    return uct_standard(child, parent_N, current_c)


FIXED_C_VARIANTS = {"no_sqrt": uct_no_sqrt, "no_ln": uct_no_ln}
VARIANTS = (*FIXED_C_VARIANTS, "decaying_c")


class UCTVariantAgent(MCTSAgent):
    """Dùng lại MCTS và thay cách chấm điểm khi chọn nút con."""

    def __init__(self, variant, **options):
        if variant not in VARIANTS:
            raise ValueError(f"Biến thể UCT không hợp lệ: {variant}")
        super().__init__(**options)
        self.variant = variant
        self.name = f"{self.name}/{variant}"

    def uct_value(self, child, parent_N):
        if self.variant == "decaying_c":
            # N tại gốc là số vòng đã xong trong lần chọn nước hiện tại.
            return uct_decaying_c(child, parent_N, self.c, self.root.N, self.iterations)
        return FIXED_C_VARIANTS[self.variant](child, parent_N, self.c)

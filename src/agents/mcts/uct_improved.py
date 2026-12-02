"""[B] Bonus tuần 4: hai cải tiến của UCT, cắm vào MCTSAgent bằng kế thừa (không sửa mcts.py).

1. UCB1-Tuned (Auer, Cesa-Bianchi, Fischer 2002): thay cận 'ln N / N_i' của UCB1 bằng cận có xét
   PHƯƠNG SAI thực nghiệm của phần thưởng của từng nước:
       V_i = (S_i / N_i) - (W_i / N_i)^2 + sqrt(2 ln N_p / N_i),   S_i = tổng bình phương phần thưởng
       UCB_i = W_i/N_i + c * sqrt( (ln N_p / N_i) * min(1/4, V_i) )
   Phần thưởng nằm trong [0,1] nên phương sai tối đa là 1/4. Nước nào kết quả ổn định (phương sai
   nhỏ) thì cần ít lần thử hơn để tin, nên bớt khám phá. Bản gốc ứng với c = 1.

2. Thiên lệch heuristic (progressive bias, Chaslot et al. 2008): cộng vào điểm UCT một số hạng
   giảm dần theo số lần thăm, lấy từ hàm lượng giá heuristic của A:
       score_i = W_i/N_i + c * sqrt(ln N_p / N_i) + beta * h_i / (N_i + 1)
   h_i = (evaluate(thế sau nước đi, người vừa đi) + 1) / 2, nằm trong [0,1]. Khi N_i nhỏ, thông
   tin heuristic dẫn đường; khi N_i lớn, số liệu mô phỏng thay thế dần.
"""
import math

from ..heuristic import evaluate
from .mcts import MCTSAgent


def _reward(node, winner):
    """Điểm của một ván theo góc nhìn của node.player: thắng 1, hòa 0.5, thua 0."""
    if winner is None:
        return 0.5
    return 1.0 if winner == node.player else 0.0


class MCTSTuned(MCTSAgent):
    """MCTS với UCB1-Tuned. Lưu thêm W2 = tổng bình phương phần thưởng ở mỗi nút."""

    def __init__(self, iterations=1000, c=1.0, select_by="N", seed=None):
        super().__init__(iterations=iterations, c=c, select_by=select_by, seed=seed)
        self.name = f"ucb1-tuned(c={c},it={iterations},{select_by})"

    def backpropagate(self, node, winner):
        while node is not None:
            r = _reward(node, winner)
            node.N += 1
            node.W += r
            node.W2 = getattr(node, "W2", 0.0) + r * r
            node = node.parent

    def uct_value(self, child, parent_N):
        if child.N == 0:
            return float("inf")
        mean = child.W / child.N
        log_term = math.log(parent_N) / child.N
        variance_bound = getattr(child, "W2", 0.0) / child.N - mean * mean + math.sqrt(2 * log_term)
        return mean + self.c * math.sqrt(log_term * min(0.25, variance_bound))


class MCTSBias(MCTSAgent):
    """MCTS với UCT chuẩn cộng thiên lệch heuristic beta * h / (N + 1)."""

    def __init__(self, iterations=1000, c=1.4, beta=1.0, select_by="N", seed=None):
        super().__init__(iterations=iterations, c=c, select_by=select_by, seed=seed)
        self.beta = beta
        self.name = f"uct-bias(c={c},beta={beta},it={iterations},{select_by})"

    def expand(self, node, game):
        child = super().expand(node, game)
        # `game` đã được áp dụng nước đi của `child`; nút kết thúc trả về chính nó (đã có h nếu từng mở)
        if child is not node and not hasattr(child, "h"):
            child.h = (evaluate(game, child.player) + 1) / 2
        return child

    def uct_value(self, child, parent_N):
        base = super().uct_value(child, parent_N)
        if child.N == 0:
            return base
        return base + self.beta * getattr(child, "h", 0.5) / (child.N + 1)

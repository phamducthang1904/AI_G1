"""[B] MCTS với UCT."""
import math
import random

from ..base import Agent
from .node import Node
from .rollout import random_rollout


class MCTSAgent(Agent):
    def __init__(self, iterations=1000, c=1.4, select_by="N", rollout_policy=random_rollout, seed=None):
        self.iterations = iterations
        self.c = c
        self.select_by = select_by        # "N" (lượt thăm nhiều nhất) hoặc "W/N"
        self.rollout_policy = rollout_policy
        self.rng = random.Random(seed)
        self.root = None
        self.name = f"mcts(c={c},it={iterations},{select_by})"

    def choose_move(self, game):
        """Vòng lặp chính: select -> expand -> simulate -> backpropagate, lặp `iterations` lần."""
        raise NotImplementedError

    # ---- 4 bước, mỗi bước một hàm để tuần 2 dễ thay thế ----
    def select(self, node, game):
        """Đi xuống bằng UCT cho tới nút chưa mở rộng hết hoặc nút kết thúc. Nhớ áp dụng nước đi lên `game`."""
        raise NotImplementedError

    def expand(self, node, game):
        raise NotImplementedError

    def simulate(self, game):
        raise NotImplementedError

    def backpropagate(self, node, winner):
        """Đi ngược lên gốc: N += 1; W += điểm theo góc nhìn của node.player."""
        raise NotImplementedError

    def uct_value(self, child, parent_N):
        """UCT = W/N + c * sqrt(ln(N_cha) / N). Nếu N == 0 thì ưu tiên thử trước (trả về +inf)."""
        raise NotImplementedError

    def best_child(self):
        """Chọn nước cuối cùng ở gốc theo self.select_by."""
        raise NotImplementedError

    def print_root_stats(self):
        """In bảng W, N, W/N của các nước con ở gốc (dùng cho report và demo)."""
        raise NotImplementedError

    def stats(self):
        return {"iterations": self.iterations}

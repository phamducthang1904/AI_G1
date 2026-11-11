"""[A] Minimax và Alpha-Beta."""
from .base import Agent


class MinimaxAgent(Agent):
    def __init__(self, depth=None, alpha_beta=False, eval_fn=None, move_ordering=False):
        self.depth = depth              # None = tìm tới hết ván (chỉ khả thi ở 3x3)
        self.alpha_beta = alpha_beta
        self.eval_fn = eval_fn
        self.move_ordering = move_ordering
        self.nodes_visited = 0
        self.name = "alphabeta" if alpha_beta else "minimax"

    def choose_move(self, game):
        self.nodes_visited = 0
        raise NotImplementedError

    def _search(self, game, depth, alpha, beta, maximizing, root_player):
        """Mỗi lần gọi nhớ tăng self.nodes_visited để lập bảng số nút."""
        raise NotImplementedError

    def stats(self):
        return {"nodes": self.nodes_visited}

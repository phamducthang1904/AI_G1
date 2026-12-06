"""[B] MCTS với UCT."""
import math
import random

from ..base import Agent
from ..solved_3x3 import optimal_moves
from .node import Node
from .rollout import random_rollout, _find_winning_move


class MCTSAgent(Agent):
    def __init__(self, iterations=1000, c=1.4, select_by="N", rollout_policy=random_rollout, seed=None,
                 tactical=False):
        self.iterations = iterations
        self.c = c
        self.select_by = select_by        # "N" (lượt thăm nhiều nhất) hoặc "W/N"
        self.rollout_policy = rollout_policy
        self.rng = random.Random(seed)
        self.tactical = tactical
        self.root = None
        self.node_count = 0
        self.name = f"mcts(c={c},it={iterations},{select_by})"

    def choose_move(self, game):
        """Vòng lặp chính: select -> expand -> simulate -> backpropagate, lặp `iterations` lần."""
        if game.is_terminal():
            raise ValueError("Game is already over.")
        if self.iterations < 1:
            raise ValueError("iterations must be positive")
        if self.tactical:
            forced = self.forced_move(game)
            if forced is not None:
                self.root = None                      # không dựng cây: root_stats() sẽ trả []
                self.node_count = 0
                return forced

        self.root = Node(
            move=None,
            parent=None,
            player=3 - game.current_player,
            untried_moves=game.legal_moves(),
        )
        self.node_count = 1

        for _ in range(self.iterations):
            sim = game.copy()                         # mỗi lần lặp chơi trên bản copy mới
            node = self.select(self.root, sim)        # 1. Selection
            node = self.expand(node, sim)             # 2. Expansion
            winner = self.simulate(sim)               # 3. Simulation
            self.backpropagate(node, winner)          # 4. Backpropagation

        return self.best_child().move

    # ---- 4 bước, mỗi bước một hàm để tuần 2 dễ thay thế ----
    def select(self, node, game):
        """Đi xuống bằng UCT cho tới nút chưa mở rộng hết hoặc nút kết thúc. Nhớ áp dụng nước đi lên `game`."""
        while node.is_fully_expanded() and node.children:
            parent_N = node.N
            node = max(node.children, key=lambda ch: self.uct_value(ch, parent_N))
            game.play(node.move)
        return node

    def forced_move(self, game):
        """Nước thắng ngay của người sắp đi; nếu không có thì nước chặn thắng ngay của đối thủ.
        Trả về None nếu không có (để MCTS tự tìm). Khi đối thủ có nhiều nước thắng ngay thì
        không chặn hết được nên cũng trả None.
        """
        legal = game.legal_moves()
        me = game.current_player
        win = _find_winning_move(game, me, legal)
        if win is not None:
            return win
        threats = [m for m in legal if _find_winning_move(game, 3 - me, [m]) is not None]
        return threats[0] if len(threats) == 1 else None

    def expand(self, node, game):
        """Mở rộng thêm 1 nút con từ một nước chưa thử. Nút kết thúc thì trả về chính nó."""
        if node.is_terminal():
            return node
        move = self.rng.choice(node.untried_moves)
        node.untried_moves.remove(move)
        game.play(move)
        child = Node(
            move=move,
            parent=node,
            player=game.last_player,                  # người vừa đi `move`
            untried_moves=[] if game.is_terminal() else game.legal_moves(),
        )
        node.children.append(child)
        self.node_count += 1
        return child

    def simulate(self, game):
        """Trả về người thắng (1, 2) hoặc None nếu hòa."""
        if game.is_terminal():
            return game.winner()
        return self.rollout_policy(game, self.rng)

    def backpropagate(self, node, winner):
        """Đi ngược lên gốc: N += 1; W += điểm theo góc nhìn của node.player."""
        while node is not None:
            node.N += 1
            if winner is None:
                node.W += 0.5                         # hòa
            elif winner == node.player:
                node.W += 1.0                         # người vừa đi nước này thắng
            # thua: cộng 0
            node = node.parent

    def uct_value(self, child, parent_N):
        """UCT = W/N + c * sqrt(ln(N_cha) / N). Nếu N == 0 thì ưu tiên thử trước (trả về +inf)."""
        if child.N == 0:
            return float("inf")
        exploit = child.W / child.N
        explore = self.c * math.sqrt(math.log(parent_N) / child.N)
        return exploit + explore

    def best_child(self, candidates=None):
        """Chọn nút con tốt nhất theo tiêu chí của agent."""
        if candidates is None:
            candidates = self.root.children
        if self.select_by == "N":
            return max(candidates, key=lambda ch: ch.N)
        if self.select_by == "W/N":
            return max(candidates, key=lambda ch: ch.win_rate())
        raise ValueError("select_by phải là 'N' hoặc 'W/N'")

    def root_stats(self):
        """Trả về list dict {move, W, N, win_rate} của các nút con ở gốc, sắp theo N giảm dần."""
        if self.root is None:
            return []
        return [{"move": ch.move, "W": ch.W, "N": ch.N, "win_rate": ch.win_rate()}
                for ch in sorted(self.root.children, key=lambda ch: -ch.N)]

    def print_root_stats(self):
        """In bảng W, N, W/N của các nút con ở gốc (dùng cho report và demo)."""
        print(f"{'move':>5} {'W':>9} {'N':>7} {'W/N':>7}")
        for row in self.root_stats():
            print(f"{row['move']:>5} {row['W']:>9.1f} {row['N']:>7} {row['win_rate']:>7.3f}")

    def stats(self):
        return {"iterations": self.root.N if self.root is not None else 0, "nodes": self.node_count}


class GuardedMCTSAgent(MCTSAgent):
    """3x3 hybrid: use exact minimax values to admit moves, then rank them with MCTS."""

    def __init__(self, **options):
        super().__init__(**options)
        self.memo = {}
        self.name = "minimax-guarded " + self.name

    def choose_move(self, game):
        allowed = optimal_moves(game, self.memo)
        preferred = super().choose_move(game)
        if preferred in allowed:
            return preferred
        candidates = [ch for ch in self.root.children if ch.move in allowed] if self.root else []
        if not candidates:
            return min(allowed)
        return self.best_child(candidates).move

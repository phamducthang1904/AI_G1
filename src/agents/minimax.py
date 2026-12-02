"""[A] Minimax và Alpha-Beta."""
from .base import Agent
from .heuristic import evaluate


class MinimaxAgent(Agent):
    """Tìm nước tốt nhất bằng Minimax, có thể bật cắt tỉa Alpha-Beta."""

    def __init__(self, depth=None, alpha_beta=False, eval_fn=None, move_ordering=False):
        self.depth = depth  # None: tìm tới hết ván, phù hợp với bàn 3x3.
        self.alpha_beta = alpha_beta
        self.eval_fn = eval_fn if eval_fn is not None else evaluate
        self.move_ordering = move_ordering
        self.nodes_visited = 0
        self.name = "alphabeta" if alpha_beta else "minimax"

    def choose_move(self, game):
        """Chọn một nước cho người đang đi trên bàn cờ."""
        self.nodes_visited = 0

        if game.is_terminal():
            raise ValueError("Game is already over.")

        root_player = game.current_player
        best_move = None
        best_score = float("-inf")

        remaining_depth = None if self.depth is None else self.depth - 1
        for move, next_game in self._candidate_positions(game):
            score = self._search(
                next_game, remaining_depth, best_score, float("inf"), False, root_player
            )

            if score > best_score:
                best_score = score
                best_move = move

        return best_move

    def _candidate_positions(self, game):
        """Lấy các thế sau một nước, ưu tiên nước mạnh nếu bật sắp xếp."""
        candidates = self._legal_positions(game)
        if not self.move_ordering:
            return candidates

        player_to_move = game.current_player
        return sorted(
            candidates,
            key=lambda candidate: self._move_priority(candidate[1], player_to_move),
            reverse=True,
        )

    def _legal_positions(self, game):
        for move in game.legal_moves():
            next_game = game.copy()
            next_game.play(move)
            yield move, next_game

    def _move_priority(self, game, player):
        """Xếp nước thắng ngay trước, rồi so điểm từ góc nhìn người vừa đi."""
        if game.winner() == player:
            return True, 0
        if game.is_draw():
            return False, 0

        return False, self.eval_fn(game, player)

    def _search(self, game, depth, alpha, beta, maximizing, root_player):
        """Tìm điểm của thế cờ từ góc nhìn của bên chọn nước ban đầu."""
        self.nodes_visited += 1

        if game.is_terminal():
            winner = game.winner()
            if winner is None:
                return 0
            return 1 if winner == root_player else -1

        if depth is not None and depth <= 0:
            return self.eval_fn(game, root_player)

        next_depth = None if depth is None else depth - 1

        if maximizing:
            best_score = float("-inf")
        else:
            best_score = float("inf")

        for _, next_game in self._candidate_positions(game):
            score = self._search(
                next_game, next_depth, alpha, beta, not maximizing, root_player
            )
            if maximizing:
                best_score = max(best_score, score)
                alpha = max(alpha, best_score)
            else:
                best_score = min(best_score, score)
                beta = min(beta, best_score)

            # Hai cận gặp nhau khi nhánh này không thể cải thiện lựa chọn ở một nút phía trên.
            if self.alpha_beta and alpha >= beta:
                break

        return best_score

    def stats(self):
        """Trả số thế cờ đã duyệt trong lần chọn nước gần nhất."""
        return {"nodes": self.nodes_visited}

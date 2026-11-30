"""[A] Minimax và Alpha-Beta."""
from .base import Agent
from .heuristic import evaluate


class MinimaxAgent(Agent):
    def __init__(self, depth=None, alpha_beta=False, eval_fn=None, move_ordering=False):
        self.depth = depth              # None = tìm tới hết ván (chỉ khả thi ở 3x3)
        self.alpha_beta = alpha_beta
        self.eval_fn = eval_fn if eval_fn is not None else evaluate
        self.move_ordering = move_ordering
        self.nodes_visited = 0
        self.name = "alphabeta" if alpha_beta else "minimax"

    def choose_move(self, game):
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
        candidates = self._legal_positions(game)
        if not self.move_ordering:
            return candidates

        player = game.current_player
        return sorted(
            candidates,
            key=lambda candidate: self._move_priority(candidate[1], player),
            reverse=True,
        )

    def _legal_positions(self, game):
        for move in game.legal_moves():
            next_game = game.copy()
            next_game.play(move)
            yield move, next_game

    def _move_priority(self, game, player):
        if game.winner() == player:
            return True, 0
        if game.is_draw():
            return False, 0

        return False, self.eval_fn(game, player)

    def _search(self, game, depth, alpha, beta, maximizing, root_player):
        self.nodes_visited += 1

        if game.is_terminal():
            winner = game.winner()

            if winner is None:
                return 0 # draw

            if winner == root_player:
                return 1 # nguoi nho AI chon nuoc win

            return -1 # thua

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

            if self.alpha_beta and alpha >= beta:
                break

        return best_score

    def stats(self):
        return {"nodes": self.nodes_visited}

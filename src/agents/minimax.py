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

        if game.is_terminal():
            raise ValueError("Game is already over.")

        root_player = game.current_player
        best_move = None
        best_score = float("-inf")

        for move in game.legal_moves():
            #thu nuoc di
            next_game = game.copy()
            next_game.play(move)

            score = self._search(next_game, self.depth, float("-inf")
                                , float("inf"), False, root_player)

            if score > best_score:
                best_score = score
                best_move = move

        return best_move

    def _search(self, game, depth, alpha, beta, maximizing, root_player):
        self.nodes_visited += 1

        if game.is_terminal():
            winner = game.winner()

            if winner is None:
                return 0 # draw

            if winner == root_player:
                return 1 # nguoi nho AI chon nuoc win

            return -1 # thua

        if maximizing:
            best_score = float("-inf")
        else:
            best_score = float("inf")

        for move in game.legal_moves():
            # tao ban co moi de test
            next_game = game.copy()
            next_game.play(move)

            # Xem ket qua 
            score = self._search(
                next_game, depth, alpha, beta, not maximizing, root_player
            )
            if maximizing:
                best_score = max(best_score, score)
            else:
                best_score = min(best_score, score)

        return best_score

    def stats(self):
        return {"nodes": self.nodes_visited}

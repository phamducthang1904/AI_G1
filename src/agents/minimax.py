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

        remaining_depth = None if self.depth is None else self.depth - 1

        for move in game.legal_moves():
            #thu nuoc di
            next_game = game.copy()
            next_game.play(move)

            score = self._search(next_game, remaining_depth, best_score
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

        if depth is not None and depth <= 0:
            if self.eval_fn is not None:
                return self.eval_fn(game, root_player)
            return 0

        next_depth = None if depth is None else depth - 1
   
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

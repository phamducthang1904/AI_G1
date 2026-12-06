"""Minimax có nút xác suất và phiên bản cắt tỉa theo cận điểm."""

import math

from src.agents.base import Agent

from .rules import DICE_FACES, FINISH, TRACK_LENGTH, YARD


def evaluate(state, player):
    """Điểm từ góc nhìn người đang tìm, luôn trong [-1, 1]."""
    winner = state.winner()
    if winner is not None:
        return 1.0 if winner == player else -1.0
    if state.is_terminal():
        return 0.0

    def progress_score(horses):
        return sum(
            max(0, progress + 1)
            + 4 * max(0, progress - TRACK_LENGTH + 1)
            + 12 * (progress >= FINISH)
            for progress in horses
        )

    return (progress_score(state.horses[player]) - progress_score(state.horses[1 - player])) / 400


def distinct_moves(state):
    """Các ngựa còn trong sân có cùng tác dụng khi được đưa ra đường đua."""
    yard_seen = False
    for horse in state.legal_moves():
        if state.horses[state.player][horse] == YARD:
            if yard_seen:
                continue
            yard_seen = True
        yield horse


class ExpectiminimaxAgent(Agent):
    """Tìm tới độ sâu cố định và tính trung bình ở nút gieo xúc xắc."""

    def __init__(self, depth=2, alpha_beta=False):
        if type(depth) is not int or depth < 1:
            raise ValueError("Độ sâu phải là số nguyên dương.")
        self.depth = depth
        self.alpha_beta = alpha_beta
        self.name = "Alpha-Beta" if alpha_beta else "Minimax"
        self.nodes = 0
        self.cutoffs = 0
        self.last_value = None

    def choose_move(self, state):
        moves = tuple(distinct_moves(state))
        if not moves:
            raise ValueError("Hãy gieo xúc xắc trước khi chọn nước.")
        self.nodes = 1
        self.cutoffs = 0
        self.last_value = -math.inf
        best_move = moves[0]
        for move in moves:
            value = self._search(
                state.play(move), self.depth - 1, state.player, self.last_value, math.inf,
            )
            if value > self.last_value:
                self.last_value, best_move = value, move
        return best_move

    def _search(self, state, depth, player, alpha, beta):
        self.nodes += 1
        if depth == 0 or state.is_terminal():
            return evaluate(state, player)
        if state.die == 0:
            return self._chance_value(state, depth, player, alpha, beta)

        maximize = state.player == player
        best = -math.inf if maximize else math.inf
        for move in distinct_moves(state):
            value = self._search(state.play(move), depth - 1, player, alpha, beta)
            if maximize:
                best = max(best, value)
                alpha = max(alpha, best)
            else:
                best = min(best, value)
                beta = min(beta, best)
            if self.alpha_beta and alpha >= beta:
                self.cutoffs += 1
                break
        return best

    def _chance_value(self, state, depth, player, alpha, beta):
        total = 0.0
        count = len(DICE_FACES)
        for index, face in enumerate(DICE_FACES, start=1):
            rolled = state.with_roll(face)
            # Một lượt bị bỏ qua cũng tiêu thụ một bước tìm kiếm.
            remaining_depth = depth if rolled.die else depth - 1
            child_alpha, child_beta = -math.inf, math.inf
            if self.alpha_beta:
                # Star1: các mặt còn lại đóng góp tối đa +1 hoặc tối thiểu -1 mỗi mặt.
                remaining = count - index
                child_alpha = count * alpha - total - remaining
                child_beta = count * beta - total + remaining
            value = self._search(rolled, remaining_depth, player, child_alpha, child_beta)
            if value <= child_alpha:
                self.cutoffs += 1
                return alpha
            if value >= child_beta:
                self.cutoffs += 1
                return beta
            total += value
        return total / count

    def stats(self):
        return {"nodes": self.nodes, "cutoffs": self.cutoffs}

"""Exact 3x3 minimax oracle for evaluation and optional safe root selection."""

def _value(game, memo):
    """Giá trị của thế cho người sắp đi: +1 thắng, 0 hòa, -1 thua (cả hai chơi tối ưu)."""
    key = tuple(game.board)
    if key in memo:
        return memo[key]
    best = -1
    for mv in game.legal_moves():
        h = game.copy()
        h.play(mv)
        v = 1 if h.winner() is not None else (0 if h.is_terminal() else -_value(h, memo))
        best = max(best, v)
        if best == 1:
            break
    memo[key] = best
    return best


def optimal_moves(game, memo=None):
    """Tập các nước tối ưu (giá trị bằng giá trị tốt nhất) của thế 3x3 chưa kết thúc."""
    if (game.size, game.win_len) != (3, 3) or game.is_terminal():
        raise ValueError("The oracle requires an unfinished 3x3 three-in-a-row game.")
    memo = {} if memo is None else memo
    vals = {}
    for mv in game.legal_moves():
        h = game.copy()
        h.play(mv)
        vals[mv] = 1 if h.winner() is not None else (0 if h.is_terminal() else -_value(h, memo))
    best = max(vals.values())
    return {mv for mv, v in vals.items() if v == best}

"""Chính sách rollout (bước Simulation): policy(game, rng) -> người thắng (1, 2) hoặc None nếu hòa."""


def random_rollout(game, rng):
    """[B, tuần 1] Chơi ngẫu nhiên tới hết ván trên BẢN COPY của game.

    Xáo trộn một lần danh sách ô trống rồi đi lần lượt: tương đương chọn đều ngẫu nhiên
    từng nước, nhưng không phải quét lại bàn cờ ở mỗi nước (nhanh hơn rõ rệt ở bàn 9x9).
    """

    g = game.copy()                       # không làm hỏng bàn cờ của cây tìm kiếm
    if g.is_terminal():
        return g.winner()
    moves = g.legal_moves()
    rng.shuffle(moves)
    for move in moves:
        g.play(move)
        winner = g.winner()
        if winner is not None:
            return winner
    return None                           # bàn đầy, không ai thắng: hòa
    
    

def heuristic_rollout(game, rng):
    """[C] Ưu tiên: thắng ngay > chặn thua ngay > nước gần quân đã đặt > ngẫu nhiên."""
    raise NotImplementedError
"""Chính sách rollout (bước Simulation): policy(game, rng) -> người thắng (1, 2) hoặc None nếu hòa."""


def random_rollout(game, rng):
    """[B, tuần 1] Chơi ngẫu nhiên tới hết ván trên BẢN COPY của game."""
    g = game.copy()                       # không làm hỏng bàn cờ của cây tìm kiếm
    while not g.is_terminal():
        g.play(rng.choice(g.legal_moves()))
    return g.winner()                     # 1, 2 hoặc None (hòa)


def heuristic_rollout(game, rng):
    """[C] Ưu tiên: thắng ngay > chặn thua ngay > nước gần quân đã đặt > ngẫu nhiên."""
    raise NotImplementedError
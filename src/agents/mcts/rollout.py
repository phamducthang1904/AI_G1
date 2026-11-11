"""Chính sách rollout (bước Simulation): policy(game, rng) -> người thắng (1, 2) hoặc None nếu hòa."""


def random_rollout(game, rng):
    """[B, tuần 1] Chơi ngẫu nhiên tới hết ván trên BẢN COPY của game."""
    raise NotImplementedError


def heuristic_rollout(game, rng):
    """[C] Ưu tiên: thắng ngay > chặn thua ngay > nước gần quân đã đặt > ngẫu nhiên."""
    raise NotImplementedError

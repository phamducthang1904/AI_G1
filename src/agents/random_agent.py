import random

from .base import Agent


class RandomAgent(Agent):
    """Đối thủ ngẫu nhiên, dùng để kiểm chứng ở 3x3 và làm mốc so sánh."""
    name = "random"

    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def choose_move(self, game):
        return self.rng.choice(game.legal_moves())

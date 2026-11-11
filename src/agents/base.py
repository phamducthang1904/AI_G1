"""Giao diện chung của mọi AI để arena và GUI gọi giống nhau."""


class Agent:
    name = "agent"

    def choose_move(self, game):
        """Nhận Game, trả về một nước đi hợp lệ (index)."""
        raise NotImplementedError

    def stats(self):
        """Số liệu của lần chọn nước gần nhất (số nút, thời gian...). Dict."""
        return {}

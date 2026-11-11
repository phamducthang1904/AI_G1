"""[A] Hàm lượng giá cho Minimax ở bàn lớn (có thể dùng lại cho rollout của C)."""


def evaluate(game, player):
    """Điểm của trạng thái theo góc nhìn `player` (càng lớn càng tốt cho player).
    Gợi ý: đếm các chuỗi 2, 3, 4 quân còn mở đầu, trọng số tăng dần;
    thắng ngay = rất lớn, thua ngay = rất âm."""
    raise NotImplementedError

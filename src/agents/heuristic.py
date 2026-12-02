"""[A] Hàm lượng giá các thế cờ chưa kết thúc."""


def evaluate(game, player):
    """Chấm các đoạn có độ dài thắng theo góc nhìn của `player`."""
    opponent = 3 - player
    weights = {2: 1, 3: 4, 4: 16}
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    score = 0

    for row in range(game.size):
        for col in range(game.size):
            for row_step, col_step in directions:
                end_row = row + (game.win_len - 1) * row_step
                end_col = col + (game.win_len - 1) * col_step
                if not (0 <= end_row < game.size and 0 <= end_col < game.size):
                    continue

                segment = [
                    game.board[(row + step * row_step) * game.size + (col + step * col_step)]
                    for step in range(game.win_len)
                ]
                own_count = segment.count(player)
                opponent_count = segment.count(opponent)

                # Đoạn có quân của cả hai bên không thể tạo chuỗi thắng.
                if opponent_count == 0:
                    score += weights.get(own_count, 0)
                elif own_count == 0:
                    score -= weights.get(opponent_count, 0)

    # Giữ điểm ước lượng giữa điểm thua (-1) và điểm thắng (1).
    return score / (abs(score) + 1)

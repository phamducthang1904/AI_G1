"""[A] Hàm lượng giá cho Minimax ở bàn lớn (có thể dùng lại cho rollout của C)."""


def evaluate(game, player):
    """Chấm các đoạn ngang, dọc và chéo theo góc nhìn `player`."""
    opponent = 3 - player
    weights = {2: 1, 3: 4, 4: 16}
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    score = 0

    for row in range(game.size):
        for col in range(game.size):
            for dr, dc in directions:
                end_row = row + (game.win_len - 1) * dr
                end_col = col + (game.win_len - 1) * dc
                if not (0 <= end_row < game.size and 0 <= end_col < game.size):
                    continue

                window = [
                    game.board[(row + step * dr) * game.size + (col + step * dc)]
                    for step in range(game.win_len)
                ]
                own_count = window.count(player)
                opponent_count = window.count(opponent)

                if opponent_count == 0:
                    score += weights.get(own_count, 0)
                elif own_count == 0:
                    score -= weights.get(opponent_count, 0)

    # Giữ điểm ước lượng giữa điểm thua (-1) và điểm thắng (1).
    return score / (abs(score) + 1)

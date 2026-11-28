"""[A] Bảng số nút Minimax và Alpha-Beta trên 3x3 và bàn lớn."""
from src import config
from src.agents.minimax import MinimaxAgent
from src.game.board import Game


def run():
    main_size = config.MAIN_SIZE
    small_position = [(0, 0), (0, 1), (1, 0), (1, 1)]
    main_position = [(0, 0), (main_size - 2, main_size // 2), (1, 0), (main_size - 1, 0)]
    cases = [
        (config.SMALL_SIZE, config.SMALL_WIN, small_position, None),
        (main_size, config.MAIN_WIN, main_position, 2),
    ]

    print(f"{'Board':<8} {'Depth':<6} {'Played moves':<22} {'Minimax':>8} {'Alpha-Beta':>10}")
    for size, win_len, positions, depth in cases:
        game = Game(size, win_len)
        moves = [row * size + col for row, col in positions]
        for move in moves:
            game.play(move)

        # Cả hai dùng cùng thứ tự nước đi để đo riêng tác động của cắt tỉa.
        minimax = MinimaxAgent(depth=depth)
        alpha_beta = MinimaxAgent(depth=depth, alpha_beta=True)
        minimax.choose_move(game)
        alpha_beta.choose_move(game)

        board_label = f"{size}x{size}"
        depth_label = "Full" if depth is None else str(depth)
        print(
            f"{board_label:<8} {depth_label:<6} {str(moves):<22} "
            f"{minimax.stats()['nodes']:>8} {alpha_beta.stats()['nodes']:>10}"
        )


if __name__ == "__main__":
    run()

"""[A] Bảng số nút Minimax và Alpha-Beta trên 3x3 và bàn lớn."""
import csv
from pathlib import Path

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
    rows = []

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
        minimax_nodes = minimax.stats()["nodes"]
        alpha_beta_nodes = alpha_beta.stats()["nodes"]
        rows.append((size, win_len, depth_label, str(moves), minimax_nodes, alpha_beta_nodes))
        print(
            f"{board_label:<8} {depth_label:<6} {str(moves):<22} "
            f"{minimax_nodes:>8} {alpha_beta_nodes:>10}"
        )

    output_path = Path(config.RESULTS_CSV_DIR) / "minimax_vs_ab.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.writer(output_file)
        writer.writerow([
            "board_size", "win_len", "depth", "played_moves", "minimax_nodes", "alpha_beta_nodes",
        ])
        writer.writerows(rows)
    print(f"\nCSV: {output_path}")


if __name__ == "__main__":
    run()

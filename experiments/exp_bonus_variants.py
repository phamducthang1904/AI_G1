"""[A/B/C] Đấu ba biến thể UCT của A với UCT chuẩn trên bàn nhỏ và bàn chính.

Chạy bằng python -m experiments.exp_bonus_variants [--workers 4].
"""
import argparse
from pathlib import Path

from experiments.match import REFERENCE, add_common_args, run_games, summarize, write_csv
from src import config
from src.agents.mcts.uct_variants import VARIANTS


def run(n_games=None, workers=1, quick=False):
    """Đo thắng, hòa, thua khi hai bên có cùng số vòng mô phỏng."""
    if n_games is None:
        n_games = 4 if quick else config.N_GAMES
    if n_games < 1 or workers < 1:
        raise ValueError("Số ván và số tiến trình phải lớn hơn 0.")

    iterations = 20 if quick else config.ITERATIONS[0]
    c = REFERENCE[1]
    standard = ("mcts", c, iterations, "N")
    boards = ((config.SMALL_SIZE, config.SMALL_WIN), (config.MAIN_SIZE, config.MAIN_WIN))
    results = []

    print(f"UCT variants vs standard (c={c}, {iterations} iterations, {n_games} games per match)",
          flush=True)
    print(f"{'Board':<8} {'Variant':<12} {'Wins':>5} {'Draws':>5} {'Losses':>6} {'Score':>7}",
          flush=True)
    for size, win_len in boards:
        board = f"{size}x{size}"
        for variant in VARIANTS:
            challenger = ("uct_variant", variant, c, iterations)
            games = run_games(challenger, standard, n_games, size, win_len, config.SEED, workers)
            summary = summarize(games)
            del summary["ms_per_move"]
            results.append({"board": board, "win_len": win_len, "variant": variant,
                            "c": c, "iterations": iterations, "seed": config.SEED, **summary})
            print(f"{board:<8} {variant:<12} {summary['wins']:>5} {summary['draws']:>5} "
                  f"{summary['losses']:>6} {summary['score']:>7.3f}", flush=True)

    if not quick:
        path = Path(config.RESULTS_CSV_DIR) / "uct_variants.csv"
        write_csv(path, results)
        print(f"\nCSV: {path}")
    return results


if __name__ == "__main__":
    parser = add_common_args(argparse.ArgumentParser(description=__doc__))
    args = parser.parse_args()
    run(args.games, args.workers, args.quick)

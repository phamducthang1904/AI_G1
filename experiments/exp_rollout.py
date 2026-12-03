"""[C] Rollout ngẫu nhiên và heuristic, cùng iteration, >= 50 ván; đo tỷ lệ thắng và thời gian mỗi nước."""

import argparse
import os

from src import config
from experiments.match import add_common_args, run_games, summarize, write_csv

BOARDS = {
    "small": ("3x3", config.SMALL_SIZE, config.SMALL_WIN),
    "main": (f"{config.MAIN_SIZE}x{config.MAIN_SIZE} ({config.MAIN_WIN} quân)", config.MAIN_SIZE, config.MAIN_WIN),
}


def run(n_games=None, boards=("small", "main"), iterations=None, workers=1, quick=False, out_name="rollout_comparison"):
    n_games = n_games or (6 if quick else config.N_GAMES)
    iterations = iterations or ([100, 500] if quick else [100, 500, 1000, 2000])
    c_val = 1.4
    summary, games = [], []

    policies_to_test = ["heuristic", "eps_greedy"]
    path = os.path.join(config.RESULTS_CSV_DIR, f"{out_name}.csv")
    games_path = os.path.join(config.RESULTS_CSV_DIR, f"{out_name}_games.csv")

    for key in boards:
        label, size, win = BOARDS[key]
        print(f"\n=== Bàn {label} | So sánh Rollout Policies (c={c_val}, {n_games} ván/cấu hình) ===")
        print(f"{'policy':>12} {'iter':>6} {'thắng':>6} {'hòa':>5} {'thua':>5} {'điểm':>6} {'ms/nước':>9}")

        for p_idx, policy in enumerate(policies_to_test):
            for j, it in enumerate(iterations):
                seed = config.SEED + 500 * p_idx + j
                spec_a = ("mcts_rollout", policy, c_val, it, "N")
                spec_b = ("mcts_rollout", "random", c_val, it, "N")

                rows = run_games(spec_a, spec_b, n_games, size, win, seed, workers)
                s = summarize(rows)
                summary.append({"board": label, "policy": policy, "iterations": it, **s})
                games += [{"board": label, "policy": policy, "iterations": it, **r} for r in rows]

                print(
                    f"{policy:>12} {it:>6} {s['wins']:>6} {s['draws']:>5} {s['losses']:>5} "
                    f"{s['score']:>6.3f} {s['ms_per_move']:>9.1f}",
                    flush=True,
                )

        # Lưu ngay file CSV sau khi chạy xong mỗi bàn
        write_csv(path, summary)
        write_csv(games_path, games)
        print(f"--> Đã lưu kết quả tại: {path}", flush=True)

    return summary


if __name__ == "__main__":
    ap = add_common_args(argparse.ArgumentParser(description=__doc__))
    ap.add_argument("--board", choices=["small", "main", "both"], default="both")
    ap.add_argument("--iterations", type=int, nargs="+", default=None)
    a = ap.parse_args()
    boards = ("small", "main") if a.board == "both" else (a.board,)
    run(a.games, boards, a.iterations, workers=a.workers, quick=a.quick)
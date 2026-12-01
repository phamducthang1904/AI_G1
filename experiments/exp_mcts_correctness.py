"""[B] Kiểm chứng MCTS không bao giờ thua trên 3x3.

MCTS (c=1.4, chọn theo N) đấu: (1) Alpha-Beta tối ưu hoàn toàn, (2) người chơi ngẫu nhiên.
Mỗi cấu hình >= 50 ván, đổi lượt đi trước. Kỳ vọng: không thua ván nào khi số iteration đủ lớn
(3x3 là trò chơi hòa nếu cả hai chơi tối ưu). Kết quả thật được ghi lại, kể cả khi MCTS có thua.

Chạy:  python -m experiments.exp_mcts_correctness [--games 50] [--quick]
"""
import argparse
import os

from src import config
from experiments.match import add_common_args, run_games, summarize, write_csv

OPPONENTS = {"alpha-beta tối ưu": ("ab", None), "ngẫu nhiên": ("random",)}


def run(n_games=None, iterations=None, workers=1, quick=False):
    n_games = n_games or (10 if quick else config.N_GAMES)
    iterations = iterations or ([100, 1000] if quick else config.ITERATIONS)
    summary, games = [], []
    for opp_name, opp in OPPONENTS.items():
        for k, it in enumerate(iterations):
            spec = ("mcts", 1.4, it, "N")
            rows = run_games(spec, opp, n_games, config.SMALL_SIZE, config.SMALL_WIN,
                             seed=config.SEED + k, workers=workers)
            s = summarize(rows)
            summary.append({"opponent": opp_name, "iterations": it, **s})
            games += [{"opponent": opp_name, "iterations": it, **r} for r in rows]
            print(f"MCTS({it:>4} it) vs {opp_name:<18} thắng {s['wins']:>3}  hòa {s['draws']:>3}  "
                  f"thua {s['losses']:>3}  ({s['games']} ván)")
    write_csv(os.path.join(config.RESULTS_CSV_DIR, "mcts_correctness.csv"), summary)
    write_csv(os.path.join(config.RESULTS_CSV_DIR, "mcts_correctness_games.csv"), games)
    losses = [s for s in summary if s["losses"] > 0]
    if not losses:
        print("=> MCTS không thua ván nào ở mọi cấu hình đã chạy.")
    else:
        print("=> MCTS CÓ thua ở:", [(s["opponent"], s["iterations"], s["losses"]) for s in losses])
    return summary


if __name__ == "__main__":
    ap = add_common_args(argparse.ArgumentParser(description=__doc__))
    a = ap.parse_args()
    run(a.games, workers=a.workers, quick=a.quick)
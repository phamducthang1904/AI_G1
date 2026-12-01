"""[B] Thí nghiệm tham số c của UCT.

Với mỗi c trong config.C_VALUES và iteration trong config.ITERATIONS, MCTS (chọn theo N) đấu
một đối thủ CHUẨN cố định: MCTS(c=1.4, 1000 iteration). Tính theo góc nhìn của cấu hình đang thử:
điểm = (thắng + 0.5 * hòa) / số ván. Chạy cho bàn 3x3 và bàn 5 quân; >= 50 ván mỗi cấu hình,
đổi lượt đi trước.

Chạy:  python -m experiments.exp_c_values [--games 50] [--board small|main|both] [--workers 4] [--quick]
Ghi:   results/csv/mcts_c_values.csv (tổng hợp), mcts_c_values_games.csv (từng ván),
       results/figures/mcts_c_<bàn>.png (đồ thị)
"""
import argparse
import os

from src import config
from experiments.match import REFERENCE, add_common_args, run_games, summarize, write_csv

BOARDS = {"small": ("3x3", config.SMALL_SIZE, config.SMALL_WIN),
          "main": (f"{config.MAIN_SIZE}x{config.MAIN_SIZE} ({config.MAIN_WIN} quân)",
                   config.MAIN_SIZE, config.MAIN_WIN)}


def run(n_games=None, boards=("small", "main"), c_values=None, iterations=None, workers=1, quick=False,
        out_name="mcts_c_values"):
    n_games = n_games or (6 if quick else config.N_GAMES)
    c_values = c_values or config.C_VALUES
    iterations = iterations or ([100, 500] if quick else config.ITERATIONS)
    summary, games = [], []
    for key in boards:
        label, size, win = BOARDS[key]
        print(f"\n=== Bàn {label} | đối thủ chuẩn: MCTS(c={REFERENCE[1]}, {REFERENCE[2]} it, {REFERENCE[3]}) ===")
        print(f"{'c':>5} {'iter':>6} {'thắng':>6} {'hòa':>5} {'thua':>5} {'điểm':>6} {'ms/nước':>9}")
        for i, c in enumerate(c_values):
            for j, it in enumerate(iterations):
                seed = config.SEED + 100 * i + j
                rows = run_games(("mcts", c, it, "N"), REFERENCE, n_games, size, win, seed, workers)
                s = summarize(rows)
                summary.append({"board": label, "c": c, "iterations": it, **s})
                games += [{"board": label, "c": c, "iterations": it, **r} for r in rows]
                print(f"{c:>5} {it:>6} {s['wins']:>6} {s['draws']:>5} {s['losses']:>5} "
                      f"{s['score']:>6.3f} {s['ms_per_move']:>9.1f}", flush=True)
        # c cho điểm cao nhất theo từng mức iteration; các c chênh nhau <= 0.02 điểm coi như ngang nhau (nhiễu)
        best = {}
        for it in iterations:
            sc = {s["c"]: s["score"] for s in summary if s["board"] == label and s["iterations"] == it}
            top = max(sc.values())
            best[it] = [c for c, v in sc.items() if v >= top - 0.02]
        print("c tốt nhất (hoặc ngang nhau, chênh <= 0.02) theo iteration:", best)
    path = os.path.join(config.RESULTS_CSV_DIR, f"{out_name}.csv")
    write_csv(path, summary)
    write_csv(os.path.join(config.RESULTS_CSV_DIR, f"{out_name}_games.csv"), games)
    try:
        from experiments.plots_mcts import plot_c_vs_iterations
        for out in plot_c_vs_iterations(path, config.RESULTS_FIG_DIR):
            print("Đã vẽ:", out)
    except ImportError:
        print("Chưa cài matplotlib/pandas nên bỏ qua bước vẽ đồ thị (pip install -r requirements.txt).")
    return summary


if __name__ == "__main__":
    ap = add_common_args(argparse.ArgumentParser(description=__doc__))
    ap.add_argument("--board", choices=["small", "main", "both"], default="both")
    ap.add_argument("--iterations", type=int, nargs="+", default=None,
                    help="danh sách iteration (mặc định: config.ITERATIONS)")
    a = ap.parse_args()
    name = "mcts_c_values" if a.board == "both" else f"mcts_c_values_{a.board}"   # chạy tách từng bàn thì ghi file riêng
    run(a.games, ("small", "main") if a.board == "both" else (a.board,), workers=a.workers, quick=a.quick,
        iterations=a.iterations, out_name=name)
"""[B] So sánh chọn nước ở gốc theo N lớn nhất với theo W/N lớn nhất, nhất là khi số lần thử ít.

Ba phần:
  1. Chất lượng nước đi (ghép cặp): trên nhiều thế cờ 3x3, mỗi lần tìm kiếm tạo MỘT cây, rồi đọc ra
     cả nước "N lớn nhất" lẫn nước "W/N lớn nhất" từ cùng cây đó. Đối chiếu với nước tối ưu (giải
     chính xác bằng minimax có nhớ). Đo: tỷ lệ chọn nước tối ưu, tỷ lệ hai cách chọn khác nhau,
     và độ ổn định (cùng thế, đổi hạt giống: tỷ lệ chọn đúng nước hay gặp nhất).
  2. Đấu trực tiếp: MCTS-N đấu MCTS-W/N, cùng c và cùng số iteration, đổi lượt đi trước.
  3. Bảng W, N, W/N tại nút gốc cho thế ví dụ (X phải chặn đường chéo của O ở ô 8).

Chạy:  python -m experiments.exp_n_vs_winrate [--games 50] [--workers 4] [--quick]
"""
import argparse
import os
import random
from collections import Counter

from src import config
from src.agents.mcts.mcts import MCTSAgent
from src.game.board import Game
from src.agents.solved_3x3 import optimal_moves
from experiments.match import add_common_args, benchmark_agent, run_games, save_match, write_csv

LOW_ITERS = [10, 20, 50, 100, 500, 1000]


# ---------- Giải chính xác 3x3 để biết nước tối ưu ----------
def random_positions(n, seed):
    """n thế 3x3 chưa kết thúc, đi ngẫu nhiên 2-5 nước (đa dạng, có thế buộc phải chặn/thắng ngay)."""
    rng, out = random.Random(seed), []
    while len(out) < n:
        g = Game(config.SMALL_SIZE, config.SMALL_WIN)
        for _ in range(rng.randint(2, 5)):
            if g.is_terminal():
                break
            g.play(rng.choice(g.legal_moves()))
        if not g.is_terminal():
            out.append(g)
    return out


# ---------- Phần 1 ----------
def quality(n_positions, n_seeds, iterations, c=1.4):
    positions = random_positions(n_positions, config.SEED)
    memo = {}
    opt = [optimal_moves(g, memo) for g in positions]
    rows = []
    for it in iterations:
        hits = {"N": 0, "W/N": 0}
        differ = 0
        picks = [{"N": Counter(), "W/N": Counter()} for _ in positions]
        for p, g in enumerate(positions):
            for s in range(n_seeds):
                agent = benchmark_agent(("mcts", c, it, "N"), config.SEED + 1000 * p + s, g.size, g.win_len)
                agent.choose_move(g)
                chosen = {}
                for rule in ("N", "W/N"):
                    agent.select_by = rule
                    chosen[rule] = agent.best_child().move
                    picks[p][rule][chosen[rule]] += 1
                    hits[rule] += chosen[rule] in opt[p]
                differ += chosen["N"] != chosen["W/N"]
        total = n_positions * n_seeds
        for rule in ("N", "W/N"):
            stability = sum(max(pk[rule].values()) / n_seeds for pk in picks) / n_positions
            rows.append({"iterations": it, "rule": rule, "searches": total,
                         "optimal_rate": hits[rule] / total, "stability": stability,
                         "differ_rate": differ / total})
        print(f"it={it:>5} | đúng tối ưu: N={hits['N']/total:.3f}  W/N={hits['W/N']/total:.3f} | "
              f"ổn định: N={rows[-2]['stability']:.3f}  W/N={rows[-1]['stability']:.3f} | "
              f"hai cách khác nhau: {differ/total:.3f}", flush=True)
    return rows


# ---------- Phần 2 ----------
def head_to_head(n_games, iterations_by_board, workers, directory, c=1.4):
    rows = []
    boards = {"3x3": (config.SMALL_SIZE, config.SMALL_WIN),
              f"{config.MAIN_SIZE}x{config.MAIN_SIZE} ({config.MAIN_WIN} quân)": (config.MAIN_SIZE, config.MAIN_WIN)}
    for (label, (size, win)), its in zip(boards.items(), iterations_by_board):
        for k, it in enumerate(its):
            res = run_games(("mcts", c, it, "N"), ("mcts", c, it, "W/N"), n_games, size, win,
                            config.SEED + 7 * k, workers)
            s = save_match(directory, "mcts_n_vs_wn_match", {"board": label, "iterations": it}, res)
            rows.append({"board": label, "iterations": it, **s})
            print(f"{label:<16} it={it:>5} | N thắng {s['wins']:>3}  hòa {s['draws']:>3}  W/N thắng {s['losses']:>3}"
                  f"  (điểm của N = {s['score']:.3f})", flush=True)
    return rows


# ---------- Phần 3 ----------
def example_position():
    """Thế ví dụ: X={1,6}, O={0,4}, đến lượt X. O đe dọa 0-4-8 nên nước đúng là ô 8."""
    g = Game(config.SMALL_SIZE, config.SMALL_WIN)
    for mv in (1, 0, 6, 4):
        g.play(mv)
    return g


def root_table(iterations_list, c=1.4):
    rows = []
    for it in iterations_list:
        g = example_position()
        agent = MCTSAgent(iterations=it, c=c, seed=config.SEED)
        agent.choose_move(g)
        print(f"\nThế ví dụ, {it} iteration, c={c} (nước đúng: ô 8)")
        agent.print_root_stats()
        rows += [{"iterations": it, **r} for r in agent.root_stats()]
    return rows


def run(n_games=None, workers=1, quick=False):
    n_games = n_games or (6 if quick else config.N_GAMES)
    print("=== 1. Chất lượng nước đi trên 3x3 (cùng cây, hai cách chọn) ===")
    q = quality(10 if quick else 40, 10 if quick else 50, [10, 50, 500] if quick else LOW_ITERS)
    write_csv(os.path.join(config.output_dir('csv', quick), "mcts_n_vs_wn_quality.csv"), q)
    print("\n=== 2. Đấu trực tiếp MCTS-N với MCTS-W/N ===")
    head_to_head(n_games, ([20, 100] if quick else [20, 100, 1000], [20, 100] if quick else [20, 100, 500]), workers, config.output_dir('csv', quick))
    print("\n=== 3. Bảng W, N, W/N tại nút gốc ===")
    r = root_table([20, 1000])
    write_csv(os.path.join(config.output_dir('csv', quick), "mcts_root_stats.csv"), r)
    try:
        from experiments.plots_mcts import plot_n_vs_wn
        print("Đã vẽ:", plot_n_vs_wn(os.path.join(config.output_dir('csv', quick), "mcts_n_vs_wn_quality.csv"),
                                     os.path.join(config.output_dir('figures', quick), "mcts_n_vs_wn.png")))
    except ImportError:
        print("Chưa cài matplotlib/pandas nên bỏ qua bước vẽ đồ thị.")


if __name__ == "__main__":
    ap = add_common_args(argparse.ArgumentParser(description=__doc__))
    a = ap.parse_args()
    run(a.games, a.workers, a.quick)
"""[B] Đồ thị cho thí nghiệm MCTS (tách riêng khỏi plots.py của C để không đụng code nhau)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def plot_c_vs_iterations(csv_path, out_dir):
    """Điểm (thắng + 0.5 hòa) theo số iteration, mỗi giá trị c một đường; mỗi bàn một file ảnh."""
    df = pd.read_csv(csv_path)
    os.makedirs(out_dir, exist_ok=True)
    outs = []
    for board, d in df.groupby("board", sort=False):
        fig, ax = plt.subplots(figsize=(6, 3))
        for c, dc in d.groupby("c"):
            dc = dc.sort_values("iterations")
            ax.plot(dc["iterations"], dc["win_rate"], marker="o", label=f"c = {c}")
        ax.set_xscale("log")
        ax.set_xlabel("Iterations per move")
        ax.set_ylabel("Win rate (wins / games)")
        ax.set_title(f"{board.split()[0]} vs. UCT reference (c=1.4, 1000 iterations)")
        small_board_limit = max(0.08, float(d["win_rate"].max()) * 1.15)
        ax.set_ylim(0, min(1.02, small_board_limit) if board == "3x3" else 1.02)
        ax.legend(ncol=2, loc="upper left", fontsize="small")
        ax.grid(alpha=0.3)
        fig.tight_layout()
        name = "".join(ch if ch.isalnum() else "_" for ch in board.split()[0])
        out = os.path.join(out_dir, f"mcts_c_{name}.png")
        fig.savefig(out, dpi=150)
        plt.close(fig)
        outs.append(out)
    return outs


def plot_n_vs_wn(csv_path, out_path):
    """Tỷ lệ chọn đúng nước tối ưu của hai cách chọn (N lớn nhất và W/N lớn nhất) theo iteration."""
    df = pd.read_csv(csv_path)
    fig, ax = plt.subplots(figsize=(6, 4))
    for rule, d in df.groupby("rule"):
        d = d.sort_values("iterations")
        ax.plot(d["iterations"], d["optimal_rate"], marker="o", label=rule)
    ax.set_xscale("log")
    ax.set_xlabel("Iterations per move")
    ax.set_ylabel("Fraction of optimal moves (3x3)")
    ax.set_ylim(0, 1.02)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path

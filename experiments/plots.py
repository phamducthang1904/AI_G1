"""[C] Vẽ đồ thị từ CSV bằng matplotlib. Lưu vào results/figures/."""
import os
import pandas as pd
import matplotlib.pyplot as plt

def plot_winrate_vs_iterations(csv_path, out_path):
    """Tỷ lệ thắng theo số iteration, mỗi giá trị c một đường."""
    df = pd.read_csv(csv_path)
    group_col = "c" if "c" in df.columns else "policy"
    y_col = "score" if "score" in df.columns else "win_rate"

    plt.figure(figsize=(7, 4.5), dpi=300)
    for val, grp in df.groupby(group_col):
        grp = grp.sort_values("iterations")
        plt.plot(grp["iterations"], grp[y_col], marker="o", linewidth=2, label=f"{group_col}={val}")

    plt.xlabel("Số vòng lặp (Iterations)")
    plt.ylabel("Tỷ lệ điểm (Score / Win Rate)")
    plt.title("Tỷ lệ thắng theo số Iterations")
    plt.ylim(0, 1.05)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    plt.savefig(out_path)
    plt.close()


def plot_node_counts(csv_path, out_path):
    df = pd.read_csv(csv_path)
    group_col = "c" if "c" in df.columns else "policy"
    y_col = "nodes" if "nodes" in df.columns else "ms_per_move"

    plt.figure(figsize=(7, 4.5), dpi=300)
    for val, grp in df.groupby(group_col):
        grp = grp.sort_values("iterations")
        plt.plot(grp["iterations"], grp[y_col], marker="s", linewidth=2, label=f"{group_col}={val}")

    plt.xlabel("Số vòng lặp (Iterations)")
    plt.ylabel("Thời gian trung bình (ms/nước)" if y_col == "ms_per_move" else "Số nút duyệt")
    plt.title("Chi phí tính toán theo số Iterations")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    plt.savefig(out_path)
    plt.close()


def plot_rollout_comparison(csv_path="results/csv/rollout_comparison.csv", out_dir="results/figures"):
    """Xuất bộ biểu đồ so sánh Rollout (tỷ lệ điểm & thời gian) cho từng kích thước bàn cờ."""
    df = pd.read_csv(csv_path)
    os.makedirs(out_dir, exist_ok=True)

    for board_name, b_df in df.groupby("board"):
        tag = "3x3" if "3x3" in board_name else "9x9"
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), dpi=300)

        for policy, p_df in b_df.groupby("policy"):
            p_df = p_df.sort_values("iterations")
            ax1.plot(p_df["iterations"], p_df["score"], marker="o", linewidth=2, label=policy)
            ax2.plot(p_df["iterations"], p_df["ms_per_move"], marker="s", linewidth=2, label=policy)

        ax1.axhline(0.5, color="gray", linestyle=":", label="random (baseline)")
        ax1.set_title(f"Bàn {board_name} - Điểm số vs Random")
        ax1.set_xlabel("Iterations")
        ax1.set_ylabel("Điểm trung bình (Score)")
        ax1.set_ylim(0, 1.05)
        ax1.grid(True, linestyle="--", alpha=0.5)
        ax1.legend()

        ax2.set_title(f"Bàn {board_name} - Thời gian mỗi nước")
        ax2.set_xlabel("Iterations")
        ax2.set_ylabel("Thời gian (ms/nước)")
        ax2.grid(True, linestyle="--", alpha=0.5)
        ax2.legend()

        plt.tight_layout()
        out_file = os.path.join(out_dir, f"rollout_comparison_{tag}.png")
        plt.savefig(out_file)
        plt.close()
        print(f"Đã xuất biểu đồ: {out_file}")


if __name__ == "__main__":
    plot_rollout_comparison()

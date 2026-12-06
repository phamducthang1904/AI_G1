"""[B] Hàm đấu dùng chung cho các thí nghiệm MCTS của B.

Một "spec" mô tả một AI bằng tuple (picklable, dùng được với multiprocessing):
    ("random",)                      người chơi ngẫu nhiên
    ("mcts", c, iterations, select_by)   MCTS-UCT, select_by = "N" hoặc "W/N"
    ("uct_variant", variant, c, iterations)   biến thể UCT, chọn theo N
    ("ab", depth)                    Alpha-Beta có sắp xếp nước đi (depth=None: tối ưu hoàn toàn)

Mỗi cặp ván đổi lượt đi trước (ván chẵn: A đi trước). Kết quả tính theo góc nhìn của A:
1.0 = A thắng, 0.5 = hòa, 0.0 = A thua. Hạt giống (seed) cố định nên chạy lại ra cùng kết quả.
"""
import csv
import os
from pathlib import Path
import tempfile
import time
from contextlib import contextmanager
from concurrent.futures import ProcessPoolExecutor
from src.agents.mcts.rollout import random_rollout, heuristic_rollout, epsilon_greedy_rollout
from src.agents.mcts.mcts import GuardedMCTSAgent, MCTSAgent
from src.agents.mcts.uct_improved import MCTSBias, MCTSTuned
from src.agents.mcts.uct_variants import UCTVariantAgent
from src.agents.minimax import MinimaxAgent
from src.agents.random_agent import RandomAgent
from src.game.board import Game

REFERENCE = ("mcts", 1.4, 1000, "N")      # đối thủ chuẩn để so các cấu hình với nhau

def _eps_greedy_rollout(game, rng):
    return epsilon_greedy_rollout(game, rng, epsilon=0.2)


def make_agent(spec, seed):
    kind = spec[0]
    if kind == "random":
        return RandomAgent(seed=seed)
    if kind == "guarded_mcts":
        _, c, iterations, rule = spec
        return GuardedMCTSAgent(iterations=iterations, c=c, select_by=rule, seed=seed)
    if kind == "mcts":
        _, c, iterations, select_by, *extra = spec
        return MCTSAgent(iterations=iterations, c=c, select_by=select_by, seed=seed,
                         tactical=bool(extra and extra[0]))
    if kind == "uct_variant":
        _, variant, c, iterations = spec
        if variant in ("tuned", "bias"):
            cls = MCTSTuned if variant == "tuned" else MCTSBias
            return cls(iterations=iterations, c=c, seed=seed)
        return UCTVariantAgent(variant, iterations=iterations, c=c, seed=seed)
    if kind == "ab":
        return MinimaxAgent(depth=spec[1], alpha_beta=True, move_ordering=True)
    if kind == "mcts_rollout":
        _, policy_name, c, iterations, select_by = spec
        policies = {"random": random_rollout, "heuristic": heuristic_rollout,
                    "eps_greedy": _eps_greedy_rollout}
        return MCTSAgent(iterations, c, select_by, policies[policy_name], seed)
    raise ValueError(f"spec không hợp lệ: {spec}")


def benchmark_agent(spec, seed, size, win):
    from experiments.native import BenchmarkMCTS, enabled
    if enabled() and (size, win) in ((3, 3), (9, 5)):
        if spec[0] == "mcts" and not any(spec[4:]):
            return BenchmarkMCTS(spec[2], spec[1], spec[3], seed)
        if spec[0] == "mcts_rollout":
            return BenchmarkMCTS(spec[3], spec[2], spec[4], seed, policy=spec[1])
        if spec[0] == "uct_variant":
            return BenchmarkMCTS(spec[3], spec[2], "N", seed, variant=spec[1])
    return make_agent(spec, seed)


def play_game(task):
    """Chơi một ván. task = (spec_a, spec_b, a_first, size, win, seed)."""
    spec_a, spec_b, a_first, size, win, seed = task
    agent_a = benchmark_agent(spec_a, seed, size, win)
    agent_b = benchmark_agent(spec_b, seed + 1, size, win)
    game = Game(size, win)
    time_a, time_b, moves_a, moves = 0.0, 0.0, 0, 0
    while not game.is_terminal():
        a_turn = (game.current_player == 1) == a_first
        t0 = time.perf_counter()
        move = (agent_a if a_turn else agent_b).choose_move(game)
        if a_turn:
            time_a += time.perf_counter() - t0
            moves_a += 1
        else:
            time_b += time.perf_counter() - t0
        game.play(move)
        moves += 1
    winner = game.winner()
    me = 1 if a_first else 2
    result = 0.5 if winner is None else (1.0 if winner == me else 0.0)
    return {"a_first": int(a_first), "result": result, "moves": moves, "seed": seed,
            "ms_per_move_a": 1000 * time_a / max(moves_a, 1),
            "ms_per_move_b": 1000 * time_b / max(moves - moves_a, 1)}


def run_games(spec_a, spec_b, n_games, size, win, seed, workers=1):
    """Cho A đấu B n_games ván (đổi lượt đi trước). Trả về list dict từng ván."""
    if n_games < 1 or workers < 1:
        raise ValueError("games and workers must be positive")
    tasks = [(spec_a, spec_b, i % 2 == 0, size, win, seed * 1_000_003 + 2 * i)
             for i in range(n_games)]
    if workers > 1:
        with ProcessPoolExecutor(workers) as ex:
            rows = list(ex.map(play_game, tasks))
    else:
        rows = [play_game(t) for t in tasks]
    for i, row in enumerate(rows):
        row["game"] = i
    return rows


def summarize(rows):
    """Gộp các ván thành thắng/hòa/thua, tỷ lệ thắng, điểm (thắng=1, hòa=0.5) và thời gian/nước của A."""
    n = len(rows)
    w = sum(r["result"] == 1.0 for r in rows)
    d = sum(r["result"] == 0.5 for r in rows)
    l = n - w - d
    return {"games": n, "wins": w, "draws": d, "losses": l,
            "win_rate": w / n, "score": (w + 0.5 * d) / n,
            "ms_per_move": sum(r["ms_per_move_a"] for r in rows) / n}


def write_csv(path, rows, fieldnames=None):
    """Ghi đè file CSV (chạy lại thí nghiệm không bị nhân đôi dòng)."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fieldnames = fieldnames or list(rows[0].keys())
    temp = tempfile.NamedTemporaryFile(mode="w", dir=Path(path).parent, newline="",
                                       encoding="utf-8", delete=False)
    try:
        with temp:
            w = csv.DictWriter(temp, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(rows)
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


@contextmanager
def file_lock(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(str(path) + ".lock", "a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield  # Closing the descriptor releases the OS lock, including after a crash.


def merge_csv(path, new_rows, key="board"):
    """Replace complete configurations, retaining every other configuration."""
    if not new_rows:
        return
    keys = (key,) if isinstance(key, str) else tuple(key)
    with file_lock(path):
        _merge_rows(path, new_rows, keys)


def _merge_rows(path, new_rows, keys):
    def identity(row):
        return tuple(str(row[k]) for k in keys)
    old = []
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            old = list(csv.DictReader(f))
    replaced = {identity(r) for r in new_rows}
    kept = [r for r in old if identity(r) not in replaced]
    fields = list(dict.fromkeys(k for row in [*new_rows, *kept] for k in row))
    write_csv(path, kept + new_rows, fieldnames=fields)


def save_match(directory, name, settings, rows):
    """Publish per-game observations before updating the matching summary."""
    path = Path(directory) / (name + ".csv")
    detailed = path.with_name(name + "_games.csv")
    summary = {**settings, **summarize(rows)}
    with file_lock(path):
        _merge_rows(detailed, [{**settings, **r} for r in rows], settings)
        _merge_rows(path, [summary], settings)
    return summary


def add_common_args(parser):
    parser.add_argument("--games", type=int, default=None, help="số ván mỗi cấu hình (mặc định: config.N_GAMES)")
    parser.add_argument("--workers", type=int, default=1, help="số tiến trình chạy song song")
    parser.add_argument("--quick", action="store_true", help="chạy nhanh để thử (ít ván, ít cấu hình)")
    return parser

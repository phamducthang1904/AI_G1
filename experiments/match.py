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
import time
from concurrent.futures import ProcessPoolExecutor
from src.agents.mcts.rollout import random_rollout, heuristic_rollout, epsilon_greedy_rollout
from src.agents.mcts.mcts import MCTSAgent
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
    if kind == "mcts":
        _, c, iterations, select_by = spec
        return MCTSAgent(iterations=iterations, c=c, select_by=select_by, seed=seed)
    if kind == "uct_variant":
        _, variant, c, iterations = spec
        return UCTVariantAgent(variant, iterations=iterations, c=c, seed=seed)
    if kind == "ab":
        return MinimaxAgent(depth=spec[1], alpha_beta=True, move_ordering=True)
    if kind == "mcts_rollout":
            _, policy_name, c, iterations, select_by = spec
            policies = {
                "random": random_rollout,
                "heuristic": heuristic_rollout,
                "eps_greedy": _eps_greedy_rollout,
            }
            agent = MCTSAgent(
                iterations=iterations,
                c=c,
                select_by=select_by,
                rollout_policy=policies[policy_name],
                seed=seed,
            )
            agent.name = f"mcts_{policy_name}(c={c},it={iterations})"
            return agent
    raise ValueError(f"spec không hợp lệ: {spec}")


def play_game(task):
    """Chơi một ván. task = (spec_a, spec_b, a_first, size, win, seed)."""
    spec_a, spec_b, a_first, size, win, seed = task
    agent_a, agent_b = make_agent(spec_a, seed), make_agent(spec_b, seed + 1)
    game = Game(size, win)
    time_a, moves_a, moves = 0.0, 0, 0
    while not game.is_terminal():
        a_turn = (game.current_player == 1) == a_first
        t0 = time.perf_counter()
        move = (agent_a if a_turn else agent_b).choose_move(game)
        if a_turn:
            time_a += time.perf_counter() - t0
            moves_a += 1
        game.play(move)
        moves += 1
    winner = game.winner()
    me = 1 if a_first else 2
    result = 0.5 if winner is None else (1.0 if winner == me else 0.0)
    return {"a_first": int(a_first), "result": result, "moves": moves,
            "ms_per_move_a": 1000 * time_a / max(moves_a, 1)}


def run_games(spec_a, spec_b, n_games, size, win, seed, workers=1):
    """Cho A đấu B n_games ván (đổi lượt đi trước). Trả về list dict từng ván."""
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
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def add_common_args(parser):
    parser.add_argument("--games", type=int, default=None, help="số ván mỗi cấu hình (mặc định: config.N_GAMES)")
    parser.add_argument("--workers", type=int, default=1, help="số tiến trình chạy song song")
    parser.add_argument("--quick", action="store_true", help="chạy nhanh để thử (ít ván, ít cấu hình)")
    return parser

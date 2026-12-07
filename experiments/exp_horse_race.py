"""Play the two Horse Race matches used in the bonus section of the paper."""

import argparse
import random
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter_ns

from experiments.match import save_match, write_csv
from src import config
from src.horse_race.mcts import RaceMCTSAgent
from src.horse_race.rules import DICE_FACES, RaceState
from src.horse_race.search import ExpectiminimaxAgent, distinct_moves


MATCHES = (("expecti_ab", "uniform"), ("uct_guided", "uct_random"))
ITERATIONS = 100
DEPTH = 2


def make_player(name, seed, iterations):
    if name == "uniform":
        return random.Random(seed)
    if name == "expecti_ab":
        return ExpectiminimaxAgent(depth=DEPTH, alpha_beta=True)
    if name in ("uct_random", "uct_guided"):
        return RaceMCTSAgent(iterations=iterations, greedy_rollout=name == "uct_guided", seed=seed)
    raise ValueError(f"Unknown horse race player: {name}")


def play_game(task):
    challenger, opponent, index, iterations = task
    a_seat = index % 2
    # Replay the same dice sequence for both starting orders in a pair.
    dice_seed = config.SEED + index // 2
    seed = 1_000_000 + index * 2
    dice = random.Random(dice_seed)
    players = [make_player(challenger, seed, iterations), make_player(opponent, seed + 1, iterations)]
    decisions, nodes, elapsed = [0, 0], [0, 0], [0, 0]
    state = RaceState()
    while not state.is_terminal():
        state = state.with_roll(dice.choice(DICE_FACES))
        if not state.die:
            continue
        moves = tuple(distinct_moves(state))
        move = moves[0]
        if len(moves) > 1:
            side = int(state.player != a_seat)
            player = players[side]
            start = perf_counter_ns()
            if isinstance(player, random.Random):
                move = player.choice(moves)
            else:
                move = player.choose_move(state)
            elapsed[side] += perf_counter_ns() - start
            decisions[side] += 1
            if not isinstance(player, random.Random):
                nodes[side] += player.stats()["nodes"]
        state = state.play(move)
    winner = state.winner()
    row = dict(game=index, a_first=int(a_seat == 0), seed=seed, dice_seed=dice_seed,
               result=0.5 if winner is None else float(winner == a_seat), rolls=state.turns)
    for side, label in enumerate(("a", "b")):
        row["decisions_" + label] = decisions[side]
        row["nodes_" + label] = nodes[side]
        row["ms_per_move_" + label] = elapsed[side] / (1_000_000 * max(1, decisions[side]))
    return row


def measure_pruning(directory, samples=25):
    rows = []
    for seed in range(config.SEED, config.SEED + samples):
        rng = random.Random(seed)
        state = RaceState()
        while True:
            state = state.with_roll(rng.choice(DICE_FACES))
            moves = tuple(distinct_moves(state))
            if state.turns >= 30 and len(moves) > 1:
                break
            if moves:
                state = state.play(rng.choice(moves))
            if state.is_terminal():
                state = RaceState()
        row = dict(seed=seed, player=state.player, die=state.die, turns=state.turns)
        for label, pruned in (("plain", False), ("pruned", True)):
            agent = ExpectiminimaxAgent(depth=3, alpha_beta=pruned)
            row[label + "_move"] = agent.choose_move(state)
            row[label + "_value"] = agent.last_value
            row[label + "_nodes"] = agent.nodes
        rows.append(row)
    write_csv(directory / "horse_race_pruning.csv", rows)


def run(quick=False, workers=1):
    if workers < 1:
        raise ValueError("workers must be positive")
    games = 2 if quick else config.N_GAMES
    iterations = 4 if quick else ITERATIONS
    directory = config.output_dir("csv", quick)
    measure_pruning(directory, 2 if quick else 25)
    for a, b in MATCHES:
        tasks = [(a, b, game, iterations) for game in range(games)]
        if workers == 1:
            rows = list(map(play_game, tasks))
        else:
            with ProcessPoolExecutor(workers) as pool:
                rows = list(pool.map(play_game, tasks))
        settings = dict(challenger=a, opponent=b, depth=DEPTH if a == "expecti_ab" else 0,
                        iterations=iterations if a == "uct_guided" else 0)
        summary = save_match(directory, "horse_race", settings, rows)
        print(a, b, summary["wins"], summary["draws"], summary["losses"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--quick", action="store_true", help="write a small smoke run to results/quick/")
    args = parser.parse_args()
    run(args.quick, args.workers)

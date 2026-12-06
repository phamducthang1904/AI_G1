"""Check the optional 3x3 hybrid against arbitrary replies and play two matches."""
import argparse

from experiments.exp_mcts_correctness import OPPONENTS
from experiments.match import add_common_args, run_games, save_match, write_csv
from src import config
from src.agents.solved_3x3 import optimal_moves
from src.game.board import Game


def verify_side(side):
    seen, outcomes, memo = set(), [0, 0, 0], {}
    def visit(game):
        key = tuple(game.board)
        if key in seen:
            return
        seen.add(key)
        if game.is_terminal():
            outcomes[game.winner() or 0] += 1
            return
        moves = optimal_moves(game, memo) if game.current_player == side else game.legal_moves()
        for move in moves:
            child = game.copy()
            child.play(move)
            visit(child)
    visit(Game())
    return {"side": side, "positions": len(seen), "terminal_wins": outcomes[side],
            "terminal_draws": outcomes[0], "terminal_losses": outcomes[3 - side]}


def run(n_games=None, workers=1, quick=False):
    directory = config.output_dir("csv", quick)
    proof = [verify_side(side) for side in (1, 2)]
    if any(row["terminal_losses"] for row in proof):
        raise AssertionError(proof)
    write_csv(directory / "guarded_proof.csv", proof)
    for name, opponent in OPPONENTS.items():
        budget = 10 if quick else 100
        games = run_games(("guarded_mcts", 1.4, budget, "N"), opponent,
                          n_games or (4 if quick else config.N_GAMES), 3, 3, config.SEED, workers)
        row = save_match(directory, "guarded_match", {"opponent": name, "iterations": budget}, games)
        print(name, row, flush=True)


if __name__ == "__main__":
    args = add_common_args(argparse.ArgumentParser(description=__doc__)).parse_args()
    run(args.games, args.workers, args.quick)

"""Test UCB1-Tuned and progressive bias against standard UCT, with a small-c control."""
import argparse

from experiments.match import add_common_args, run_games, save_match
from src import config


def run(n_games=None, workers=1, quick=False):
    setups = [("tuned", 1.0), ("tuned", 2.0), ("bias", 1.4), ("control", 0.5)]
    for size, win in [(3, 3), (9, 5)]:
        for budget in ([20] if quick else [100, 500, 1000]):
            reference = ("mcts", 1.4, budget, "N")
            for variant, c in setups:
                challenger = (("mcts", c, budget, "N") if variant == "control"
                              else ("uct_variant", variant, c, budget))
                games = run_games(challenger, reference, n_games or (4 if quick else config.N_GAMES),
                                  size, win, config.SEED + budget, workers)
                settings = {"board": f"{size}x{size}", "variant": variant, "c": c, "iterations": budget}
                row = save_match(config.output_dir("csv", quick), "uct_improvements", settings, games)
                print(settings, row["score"], flush=True)


if __name__ == "__main__":
    args = add_common_args(argparse.ArgumentParser(description=__doc__)).parse_args()
    run(args.games, args.workers, args.quick)

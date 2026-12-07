import csv
import random

import pytest

from experiments.match import save_match
from src.agents.mcts.mcts import GuardedMCTSAgent, MCTSAgent
from src.agents.mcts.rollout import epsilon_greedy_rollout
from src.agents.solved_3x3 import optimal_moves
from src.game.board import Game


@pytest.mark.parametrize("moves", [[1, 3, 2, 4], [1, 4, 2]])
def test_epsilon_zero_can_win_or_block_at_cell_zero(monkeypatch, moves):
    game = Game()
    for move in moves:
        game.play(move)
    rollout = game.copy()
    played = []
    play = rollout.play
    def record(move):
        played.append(move)
        play(move)
    monkeypatch.setattr(game, "copy", lambda: rollout)
    monkeypatch.setattr(rollout, "play", record)
    epsilon_greedy_rollout(game, random.Random(0), epsilon=0)
    assert played[0] == 0


def test_partial_rerun_replaces_all_old_games_for_only_that_configuration(tmp_path):
    def save(budget, results):
        rows = [{"game": i, "result": score, "ms_per_move_a": 1}
                for i, score in enumerate(results)]
        save_match(tmp_path, "rollouts", {"board": "9x9", "policy": "heuristic",
                                          "iterations": budget}, rows)
    save(100, [0, 1])
    save(500, [1, 0])
    save(100, [0.5])
    with (tmp_path / "rollouts_games.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert sorted((r["iterations"], r["game"], r["result"]) for r in rows) == [
        ("100", "0", "0.5"), ("500", "0", "1"), ("500", "1", "0")]


def test_forced_move_statistics_reset_after_previous_search(capsys):
    agent = MCTSAgent(iterations=4, tactical=True)
    game = Game()
    agent.choose_move(game)
    for move in (1, 3, 2, 4):
        game.play(move)
    assert agent.choose_move(game) == 0
    assert agent.stats() == {"iterations": 0, "nodes": 0}
    agent.print_root_stats()
    assert len(capsys.readouterr().out.splitlines()) == 1


def test_3x3_guard_handles_a_losing_seed_and_an_unexpanded_optimal_move():
    game = Game()
    game.play(0)
    assert MCTSAgent(iterations=1000, seed=8).choose_move(game) == 6
    assert GuardedMCTSAgent(iterations=1000, seed=8).choose_move(game) == 4
    one = GuardedMCTSAgent(iterations=1, seed=8)
    assert one.choose_move(game) == 4
    assert one.root.N == 1


def test_all_oracle_choices_are_unbeatable_from_empty_board_on_both_sides():
    memo = {}
    for guarded_side in (1, 2):
        seen = set()
        def visit(game):
            board = tuple(game.board)
            if board in seen:
                return
            seen.add(board)
            if game.is_terminal():
                assert game.winner() in (None, guarded_side)
                return
            allowed = (optimal_moves(game, memo) if game.current_player == guarded_side
                       else game.legal_moves())
            for move in allowed:
                child = game.copy()
                child.play(move)
                visit(child)
        visit(Game())

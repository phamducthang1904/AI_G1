import math
import random

import pytest

from experiments.exp_horse_race import play_game
from src.horse_race.board_view import BOARD_SIZE, HOME_CELLS, TRACK_CELLS, rotate
from src.horse_race.mcts import Node, RaceMCTSAgent
from src.horse_race.rules import DICE_FACES, MAX_TURNS, TRACK_LENGTH, YARD, RaceState, track_square
from src.horse_race.search import ExpectiminimaxAgent, distinct_moves, evaluate


def test_board_has_four_continuous_sectors_and_two_opposite_starts():
    assert len(set(TRACK_CELLS)) == len(TRACK_CELLS) == TRACK_LENGTH
    assert all(
        max(abs(row_a - row_b), abs(col_a - col_b)) == 1
        for (row_a, col_a), (row_b, col_b) in zip(TRACK_CELLS, TRACK_CELLS[1:] + TRACK_CELLS[:1])
    )
    home_cells = {cell for lane in HOME_CELLS for cell in lane}
    assert len(home_cells) == 4 * 6 and not home_cells.intersection(TRACK_CELLS)
    assert all(0 <= coordinate < BOARD_SIZE for cell in home_cells for coordinate in cell)
    assert TRACK_CELLS[track_square(1, 0)] == rotate(*TRACK_CELLS[track_square(0, 0)], 2)


def test_roll_pass_launch_bonus_and_occupied_start():
    state = RaceState()
    passed = state.with_roll(3)
    assert (passed.player, passed.die, passed.turns) == (1, 0, 1)
    assert passed.horses == state.horses

    launched = state.with_roll(6).play(3)
    assert launched.horses[0][3] == 0
    assert launched.player == 0 and launched.die == 0
    assert launched.with_roll(1).legal_moves() == (3,)
    assert launched.with_roll(1).play(3).player == 1
    assert state.horses[0][3] == YARD

    blocked_six = RaceState(((54, 55, 56, 53), (YARD,) * 4)).with_roll(6)
    assert (blocked_six.player, blocked_six.die, blocked_six.turns) == (1, 0, 1)


def test_blocking_and_capture_wrap_track():
    horses = ((5, 0, YARD, YARD), (34, YARD, YARD, YARD))
    assert RaceState(horses, die=4).legal_moves() == (1,)
    assert RaceState(horses, die=5).legal_moves() == ()
    captured = RaceState(horses).with_roll(3).play(0)
    assert captured.horses == ((8, 0, YARD, YARD), (YARD,) * 4)

    second_player = RaceState(((0, YARD, YARD, YARD), (24, YARD, YARD, YARD)), player=1)
    after = second_player.with_roll(2).play(0)
    assert after.horses[0][0] == YARD and after.horses[1][0] == 26


def test_home_has_exact_finish_and_no_jump_or_capture():
    horses = ((51, 55, 56, 57), (25, YARD, YARD, YARD))
    assert RaceState(horses, die=4).legal_moves() == ()
    winning = RaceState(horses).with_roll(3).play(0)
    assert winning.horses[0] == (54, 55, 56, 57)
    assert winning.horses[1] == horses[1]
    assert winning.is_terminal() and winning.winner() == 0
    assert not winning.legal_moves()
    with pytest.raises(ValueError):
        winning.with_roll(1)


def test_turn_limit_and_rejecting_invalid_actions():
    state = RaceState(turns=MAX_TURNS - 1)
    assert state.with_roll(2).is_terminal() and state.with_roll(2).winner() is None
    for face in (0, 7, True, 1.5):
        with pytest.raises(ValueError):
            state.with_roll(face)
    rolled = state.with_roll(1)
    with pytest.raises(ValueError):
        rolled.with_roll(6)
    for move in (-1, 4, True, "0"):
        with pytest.raises(ValueError):
            rolled.play(move)


def test_expectiminimax_averages_faces_and_counts_bonus_turn_correctly():
    state = RaceState(((11, 3, YARD, YARD), (23, 15, YARD, YARD)), die=6)
    player = state.player

    def reply_value(position):
        if not position.die:
            return evaluate(position, player)
        scores = [evaluate(position.play(move), player) for move in position.legal_moves()]
        return max(scores) if position.player == player else min(scores)

    expected = {
        move: sum(reply_value(state.play(move).with_roll(face)) for face in DICE_FACES) / 6
        for move in state.legal_moves()
    }
    agent = ExpectiminimaxAgent(depth=2)
    assert expected[agent.choose_move(state)] == max(expected.values())
    assert agent.last_value == pytest.approx(max(expected.values()))


def test_alpha_beta_matches_uncut_search_and_prunes():
    rng = random.Random(91)
    samples = []
    state = RaceState()
    while len(samples) < 25:
        if state.is_terminal():
            state = RaceState()
        elif state.die:
            if len(tuple(distinct_moves(state))) > 1:
                samples.append(state)
            state = state.play(rng.choice(state.legal_moves()))
        else:
            state = state.with_roll(rng.choice(DICE_FACES))

    pruned = 0
    for state in samples:
        minimax = ExpectiminimaxAgent(depth=3)
        alpha_beta = ExpectiminimaxAgent(depth=3, alpha_beta=True)
        assert alpha_beta.choose_move(state) == minimax.choose_move(state)
        assert alpha_beta.last_value == pytest.approx(minimax.last_value)
        assert alpha_beta.nodes <= minimax.nodes
        pruned += alpha_beta.cutoffs
    assert pruned > 0


@pytest.mark.parametrize("greedy", [False, True])
def test_mcts_visits_and_seeded_choices(greedy):
    state = RaceState(((11, 3, YARD, YARD), (23, 15, YARD, YARD)), die=6)
    first = RaceMCTSAgent(iterations=90, seed=4, greedy_rollout=greedy)
    second = RaceMCTSAgent(iterations=90, seed=4, greedy_rollout=greedy)
    move = first.choose_move(state)
    assert move in state.legal_moves() and move == second.choose_move(state)
    assert first.root.visits == sum(child.visits for child in first.root.children.values()) == 90
    for child in first.root.children.values():
        assert set(child.children).issubset(DICE_FACES)
    assert any(child.children for child in first.root.children.values())
    assert state.die == 6


def test_mcts_looks_for_high_value_for_the_side_to_move():
    agent = RaceMCTSAgent(c=0)
    parent = Node(RaceState(player=1), visits=20)
    child = Node(parent.state, visits=10, value_sum=8)
    assert agent._uct(child, parent, 1) == pytest.approx(0.8)
    assert agent._uct(child, parent, 0) == pytest.approx(0.2)


def test_chance_pruning_returns_a_bound():
    state = RaceState(((10, YARD, YARD, YARD), (YARD,) * 4))
    agent = ExpectiminimaxAgent(depth=1, alpha_beta=True)
    bound = agent._chance_value(state, 1, player=0, alpha=0.95, beta=math.inf)
    value = ExpectiminimaxAgent(depth=1)._chance_value(state, 1, player=0, alpha=-math.inf, beta=math.inf)
    assert value <= bound <= 0.95
    assert agent.cutoffs > 0


def test_race_match_reuses_dice_and_reverses_challenger_statistics():
    # Deterministic self-play follows exactly the same board trajectory in each seat order.
    first, second = (play_game(("expecti_ab", "expecti_ab", index, 0)) for index in (0, 1))
    assert (first["a_first"], second["a_first"]) == (1, 0)
    assert first["dice_seed"] == second["dice_seed"] and first["seed"] != second["seed"]
    assert first["rolls"] == second["rolls"]
    assert first["result"] + second["result"] == 1.0
    for field in ("decisions", "nodes"):
        assert first[field + "_a"] == second[field + "_b"] > 0
        assert first[field + "_b"] == second[field + "_a"] > 0

import math

import pytest

from experiments.match import make_agent
from src.agents.mcts.mcts import MCTSAgent
from src.agents.mcts.node import Node
from src.agents.mcts.uct_variants import (
    VARIANTS,
    uct_decaying_c,
    uct_no_ln,
    uct_no_sqrt,
    uct_standard,
)
from src.game.board import Game


def test_uct_variant_formulas():
    child = Node()
    child.N = 8
    child.W = 6
    parent_visits, c = 32, 1.4

    assert uct_standard(child, parent_visits, c) == MCTSAgent(c=c).uct_value(child, parent_visits)
    assert uct_no_sqrt(child, parent_visits, c) == pytest.approx(0.75 + c * math.log(32) / 8)
    assert uct_no_ln(child, parent_visits, c) == pytest.approx(0.75 + 2 * c)
    assert uct_decaying_c(child, parent_visits, c, 0, 1) == uct_standard(child, parent_visits, c)


def test_unvisited_child_keeps_priority_in_every_variant():
    child = Node()
    assert uct_standard(child, 0, 1.4) == math.inf
    assert uct_no_sqrt(child, 0, 1.4) == math.inf
    assert uct_no_ln(child, 0, 1.4) == math.inf
    assert uct_decaying_c(child, 0, 1.4, 99, 100) == math.inf


def test_decaying_c_uses_completed_iterations_at_the_root():
    agent = make_agent(("uct_variant", "decaying_c", 1.4, 41), seed=42)
    agent.root = Node()
    child = Node()
    child.N, child.W = 4, 2

    agent.root.N = 20
    assert agent.uct_value(child, 8) == uct_standard(child, 8, 0.7)
    agent.root.N = 40
    assert agent.uct_value(child, 8) == 0.5


@pytest.mark.parametrize("variant", VARIANTS)
def test_match_factory_runs_uct_variant_with_same_search_budget(variant):
    game = Game()
    agent = make_agent(("uct_variant", variant, 1.4, 40), seed=42)

    move = agent.choose_move(game)

    assert move in game.legal_moves()
    assert game.last_move is None
    assert agent.root.N == 40
    assert agent.root_stats()[0]["move"] == move

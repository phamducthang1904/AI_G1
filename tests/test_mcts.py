"""[B] Test cho MCTS."""
import math

from src.game.board import Game
from src.agents.mcts.node import Node
from src.agents.mcts.mcts import MCTSAgent
from src.agents.random_agent import RandomAgent


def test_node_expansion_flags():
    n = Node(untried_moves=[0, 1])
    assert not n.is_fully_expanded() and not n.is_terminal()
    n.untried_moves = []
    assert n.is_fully_expanded() and n.is_terminal()      # chưa có con -> kết thúc
    n.children.append(Node(parent=n))
    assert n.is_fully_expanded() and not n.is_terminal()  # có con -> không phải nút kết thúc


def test_uct_unvisited_child_is_prioritized():
    agent = MCTSAgent()
    unvisited = Node()
    visited = Node(); visited.N, visited.W = 5, 5.0
    assert agent.uct_value(unvisited, 6) == math.inf
    assert agent.uct_value(visited, 6) < agent.uct_value(unvisited, 6)


def test_backprop_updates_N_up_to_root():
    root = Node(player=2)
    a = Node(parent=root, player=1)
    b = Node(parent=a, player=2)
    MCTSAgent().backpropagate(b, winner=1)
    assert (root.N, a.N, b.N) == (1, 1, 1)


def test_backprop_W_uses_correct_player_perspective():
    root = Node(player=2)
    a = Node(parent=root, player=1)
    b = Node(parent=a, player=2)
    agent = MCTSAgent()
    agent.backpropagate(b, winner=1)     # người 1 thắng
    assert a.W == 1.0 and b.W == 0.0 and root.W == 0.0
    agent.backpropagate(b, winner=None)  # hòa
    assert a.W == 1.5 and b.W == 0.5


def test_mcts_takes_immediate_win():
    game = Game()
    for m in [0, 3, 1, 4]:               # X: 0,1  O: 3,4  -> X đi, thắng ở ô 2
        game.play(m)
    assert MCTSAgent(iterations=1000, seed=0).choose_move(game) == 2


def test_mcts_blocks_immediate_loss():
    game = Game()
    for m in [0, 4, 1]:                  # X: 0,1  O: 4 -> O phải chặn ô 2
        game.play(m)
    assert MCTSAgent(iterations=2000, seed=0).choose_move(game) == 2


def test_mcts_does_not_modify_original_game():
    game = Game()
    game.play(4)
    before = (game.board[:], game.current_player)
    MCTSAgent(iterations=100, seed=0).choose_move(game)
    assert (game.board, game.current_player) == before
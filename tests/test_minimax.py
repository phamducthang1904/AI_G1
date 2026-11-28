from src.game.board import Game
from src.agents.minimax import MinimaxAgent


def test_minimax_takes_immediate_win():
    game = Game()

    for move in [0, 3, 1, 4]:
        game.play(move)

    ai = MinimaxAgent()
    chosen_move = ai.choose_move(game)

    assert chosen_move == 2

def test_alpha_beta_blocks_win_with_fewer_nodes():
    game = Game()
    for move in [0, 1, 2, 4]:
        game.play(move)

    minimax = MinimaxAgent()
    alpha_beta = MinimaxAgent(alpha_beta=True)

    minimax_move = minimax.choose_move(game)
    alpha_beta_move = alpha_beta.choose_move(game)

    assert minimax_move == 7
    assert alpha_beta_move == minimax_move
    assert alpha_beta.stats()["nodes"] < minimax.stats()["nodes"]
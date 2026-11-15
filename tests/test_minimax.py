from src.game.board import Game
from src.agents.minimax import MinimaxAgent


def test_minimax_takes_immediate_win():
    game = Game()

    for move in [0, 3, 1, 4]:
        game.play(move)

    ai = MinimaxAgent()
    chosen_move = ai.choose_move(game)

    assert chosen_move == 2
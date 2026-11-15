"""[A] 8-10 test cho luật chơi. Bỏ pytest.skip khi viết xong từng test."""
import pytest
from src.game.board import Game


def test_horizontal_win():
    game = Game()

    game.play(0)  # X
    game.play(3)  # O
    game.play(1)  # X
    game.play(4)  # O

    assert game.winner() is None # kiem tra dieu kien truoc nuoc cuoi chua dc co winner

    game.play(2)  # X win theo hang ngang

    assert game.winner() == 1

def test_vertical_win():
    game = Game()

    for move in [0, 1, 6, 2, 3]:
        game.play(move)

    assert game.winner() == 1
    assert game.is_terminal()

def test_main_diagonal_win():
    game = Game()

    for move in [0, 1, 8, 2, 4]:
        game.play(move)

    assert game.winner() == 1

def test_anti_diagonal_win():
    game = Game()

    for move in [2, 0, 6, 1, 4]:
        game.play(move)

    assert game.winner() == 1

def test_draw():
    game = Game()

    for move in [0, 1, 2, 4, 3, 5, 7, 6, 8]:
        game.play(move)

    assert game.winner() is None
    assert game.is_draw()
    assert game.is_terminal()
    assert game.result_for(1) == 0.5
    assert game.result_for(2) == 0.5

def test_illegal_move_occupied_cell():
    game = Game()

    game.play(4)

    with pytest.raises(ValueError):
        game.play(4)

    assert game.board[4] == 1
    assert game.current_player == 2

def test_turn_switches():
    game = Game()

    assert game.current_player == 1

    game.play(0)
    assert game.last_player == 1
    assert game.current_player == 2

    game.play(1)
    assert game.last_player == 2
    assert game.current_player == 1

def test_win_len_5_on_larger_board():
    game = Game(size=9, win_len=5)

    for move in [0, 9, 1, 10, 3, 11, 4, 12]:
        game.play(move)

    assert game.winner() is None
    game.play(2)
    assert game.winner() == 1


def test_invalid_moves_outside_board():
    game = Game()

    for move in [-1, 9]:
        with pytest.raises(ValueError):
            game.play(move)

    assert game.current_player == 1
    assert len(game.legal_moves()) == 9


def test_cannot_play_after_win():
    game = Game()
    
    for move in [0, 3, 1, 4, 2]:
        game.play(move)

    with pytest.raises(ValueError):
        game.play(5)

    assert game.board[5] == Game.EMPTY
    assert game.result_for(1) == 1.0
    assert game.result_for(2) == 0.0

"""[B] Test cho MCTS. Bỏ pytest.skip khi viết xong từng test."""
import pytest


def test_node_expansion_flags():
    pytest.skip("TODO: is_fully_expanded / is_terminal")

def test_uct_unvisited_child_is_prioritized():
    pytest.skip("TODO: N=0 phải được ưu tiên, không chia cho 0")

def test_backprop_updates_N_up_to_root():
    pytest.skip("TODO")

def test_backprop_W_uses_correct_player_perspective():
    pytest.skip("TODO: lỗi dễ mắc nhất")

def test_mcts_takes_immediate_win():
    pytest.skip("TODO: có nước thắng ngay thì phải chọn")

def test_mcts_blocks_immediate_loss():
    pytest.skip("TODO")

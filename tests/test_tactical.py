"""Test cho chế độ tactical của MCTS (thắng ngay / chặn thua ngay) và merge_csv."""
from src.game.board import Game
from src.agents.mcts.mcts import MCTSAgent
from experiments.match import merge_csv, write_csv
import csv


def _play(size, win, moves):
    g = Game(size, win)
    for m in moves:
        g.play(m)
    return g


def test_tactical_takes_immediate_win_on_9x9():
    # X: 37,38,39,40 (hàng 4); O rải rác. Đến lượt X, thắng ở ô 36 hoặc 41.
    g = _play(9, 5, [37, 0, 38, 2, 39, 8, 40, 20])
    for seed in range(5):
        assert MCTSAgent(iterations=50, seed=seed, tactical=True).choose_move(g) in (36, 41)


def test_tactical_blocks_immediate_loss_on_9x9():
    # X: 37..40, O đã chặn 36 -> O phải chặn 41.
    g = _play(9, 5, [37, 36, 38, 2, 39, 8, 40])
    for seed in range(5):
        assert MCTSAgent(iterations=50, seed=seed, tactical=True).choose_move(g) == 41


def test_tactical_falls_back_to_search_without_forced_move():
    g = _play(9, 5, [40])
    agent = MCTSAgent(iterations=50, seed=0, tactical=True)
    move = agent.choose_move(g)
    assert move in g.legal_moves()
    assert agent.root is not None and agent.root.N == 50


def test_tactical_two_threats_still_returns_legal_move():
    # X có hai nước thắng ngay (36 và 41 đều mở); O không chặn hết được.
    g = _play(9, 5, [37, 0, 38, 2, 39, 8, 40])
    # đổi bên: ép O đi trong thế X đang có 2 đầu mở
    agent = MCTSAgent(iterations=50, seed=0, tactical=True)
    assert agent.forced_move(g) is None
    move = agent.choose_move(g)
    assert move in g.legal_moves()
    assert agent.root.N == 50


def test_default_agent_is_pure_mcts():
    g = _play(9, 5, [37, 0, 38, 2, 39, 8, 40, 20])
    agent = MCTSAgent(iterations=30, seed=0)
    agent.choose_move(g)
    assert agent.root is not None and agent.root.N == 30     # luôn dựng cây, không đi tắt


def test_root_stats_empty_after_forced_move():
    g = _play(9, 5, [37, 0, 38, 2, 39, 8, 40, 20])
    agent = MCTSAgent(iterations=30, seed=0, tactical=True)
    agent.choose_move(g)
    assert agent.root_stats() == []


def test_merge_csv_keeps_other_boards(tmp_path):
    path = str(tmp_path / "r.csv")
    write_csv(path, [{"board": "3x3", "score": 0.5}])
    merge_csv(path, [{"board": "9x9", "score": 0.7}])
    merge_csv(path, [{"board": "9x9", "score": 0.9}])        # chạy lại 9x9: thay, không nhân đôi
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert sorted((r["board"], r["score"]) for r in rows) == [("3x3", "0.5"), ("9x9", "0.9")]

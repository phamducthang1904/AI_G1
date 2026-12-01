"""[B] Test cho các hàm dùng chung của thí nghiệm MCTS."""
from src.game.board import Game
from experiments.match import play_game, run_games, summarize
from experiments.exp_n_vs_winrate import optimal_moves, example_position


def test_optimal_moves_win_block_and_empty_board():
    # X có 0,1 và đến lượt: ô 2 thắng ngay là nước duy nhất tối ưu
    g = Game(3, 3)
    for mv in (0, 3, 1, 4):
        g.play(mv)
    assert optimal_moves(g) == {2}
    # thế ví dụ: O đe dọa 0-4-8, X chỉ không thua nếu chặn ô 8
    assert optimal_moves(example_position()) == {8}
    # bàn trống 3x3 là hòa: mọi nước đi đầu đều hòa nên đều tối ưu
    assert optimal_moves(Game(3, 3)) == set(range(9))


def test_run_games_alternates_first_player_and_is_reproducible():
    a = run_games(("random",), ("random",), 4, 3, 3, seed=1)
    b = run_games(("random",), ("random",), 4, 3, 3, seed=1)
    assert [r["a_first"] for r in a] == [1, 0, 1, 0]
    assert [r["result"] for r in a] == [r["result"] for r in b]
    assert all(r["result"] in (0.0, 0.5, 1.0) for r in a)


def test_summarize_counts_and_score():
    rows = [{"result": 1.0, "ms_per_move_a": 2}, {"result": 0.5, "ms_per_move_a": 4},
            {"result": 0.0, "ms_per_move_a": 6}, {"result": 1.0, "ms_per_move_a": 8}]
    s = summarize(rows)
    assert (s["wins"], s["draws"], s["losses"]) == (2, 1, 1)
    assert s["score"] == 0.625 and s["ms_per_move"] == 5


def test_mcts_root_stats_sorted_by_visits():
    from src.agents.mcts.mcts import MCTSAgent
    agent = MCTSAgent(iterations=200, seed=0)
    agent.choose_move(example_position())
    stats = agent.root_stats()
    assert [s["N"] for s in stats] == sorted((s["N"] for s in stats), reverse=True)
    assert stats[0]["move"] == 8
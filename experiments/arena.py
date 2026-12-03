"""[C] Đấu trường: cho hai AI đấu n ván, đổi lượt đi trước, ghi CSV."""
import time
from experiments.match import write_csv

def play_game(agent_first, agent_second, game_factory):
    """Chơi 1 ván. Trả về kết quả (1 = người đi trước thắng, 2, hoặc 0 = hòa), số nước, thời gian."""
    game = game_factory()
    agents = {1: agent_first, 2: agent_second}
    while not game.is_terminal():
        player = game.current_player
        move = agents[player].choose_move(game)
        game.play(move)
    winner = game.winner()
    return winner if winner in (1, 2) else 0


def run_match(agent_a, agent_b, n_games, game_factory, csv_path):
    """n_games ván, đổi lượt đi trước giữa các ván. Mỗi ván ghi một dòng vào csv_path
    (ván số, ai đi trước, kết quả theo agent_a, số nước, thời gian...).
    Trả về (thắng, hòa, thua) của agent_a."""
    wins = draws = losses = 0
    rows = []

    for i in range(n_games):
        a_first = (i % 2 == 0)
        t0 = time.perf_counter()
        if a_first:
            raw_res = play_game(agent_a, agent_b, game_factory)
            res_a = 1.0 if raw_res == 1 else (0.0 if raw_res == 2 else 0.5)
        else:
            raw_res = play_game(agent_b, agent_a, game_factory)
            res_a = 1.0 if raw_res == 2 else (0.0 if raw_res == 1 else 0.5)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        if res_a == 1.0:
            wins += 1
        elif res_a == 0.5:
            draws += 1
        else:
            losses += 1

        rows.append({
            "game": i + 1,
            "a_first": int(a_first),
            "result_a": res_a,
            "time_ms": round(elapsed_ms, 2),
        })

    if csv_path:
        write_csv(csv_path, rows)
    return wins, draws, losses


"""[C] Đấu trường: cho hai AI đấu n ván, đổi lượt đi trước, ghi CSV."""


def play_game(agent_first, agent_second, game_factory):
    """Chơi 1 ván. Trả về kết quả (1 = người đi trước thắng, 2, hoặc 0 = hòa), số nước, thời gian."""
    raise NotImplementedError


def run_match(agent_a, agent_b, n_games, game_factory, csv_path):
    """n_games ván, đổi lượt đi trước giữa các ván. Mỗi ván ghi một dòng vào csv_path
    (ván số, ai đi trước, kết quả theo agent_a, số nước, thời gian...).
    Trả về (thắng, hòa, thua) của agent_a."""
    raise NotImplementedError

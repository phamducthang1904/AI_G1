"""Chính sách rollout (bước Simulation): policy(game, rng) -> người thắng (1, 2) hoặc None nếu hòa."""


def random_rollout(game, rng):
    """[B, tuần 1] Chơi ngẫu nhiên tới hết ván trên BẢN COPY của game.

    Xáo trộn một lần danh sách ô trống rồi đi lần lượt: tương đương chọn đều ngẫu nhiên
    từng nước, nhưng không phải quét lại bàn cờ ở mỗi nước (nhanh hơn rõ rệt ở bàn 9x9).
    """

    g = game.copy()                       # không làm hỏng bàn cờ của cây tìm kiếm
    if g.is_terminal():
        return g.winner()
    moves = g.legal_moves()
    rng.shuffle(moves)
    for move in moves:
        g.play(move)
        winner = g.winner()
        if winner is not None:
            return winner
    return None                           # bàn đầy, không ai thắng: hòa
    
    

def _find_winning_move(g, player, legal_moves):
    """Kiểm tra xem `player` có nước nào đánh vào là thắng ngay không."""
    for move in legal_moves:
        g_test = g.copy()
        g_test.current_player = player
        g_test.play(move)
        if g_test.winner() == player:
            return move
    return None


def _get_neighbor_moves(g, legal_moves, radius=1):
    """Lọc các ô trống nằm gần (trong bán kính `radius`) các quân đã đặt trên bàn."""
    size = g.size
    occupied = [idx for idx, val in enumerate(g.board) if val != 0]
    if not occupied:
        center = (size // 2) * size + (size // 2)
        return [center] if center in legal_moves else legal_moves

    occupied_coords = [(idx // size, idx % size) for idx in occupied]
    neighbors = []
    for move in legal_moves:
        r, c = move // size, move % size
        for orow, ocol in occupied_coords:
            if abs(r - orow) <= radius and abs(c - ocol) <= radius:
                neighbors.append(move)
                break
    return neighbors if neighbors else legal_moves


def heuristic_rollout(game, rng):
    """[C] Ưu tiên: thắng ngay > chặn thua ngay > nước gần quân đã đặt > ngẫu nhiên."""
    g = game.copy()
    while not g.is_terminal():
        legal_moves = g.legal_moves()
        me = g.current_player
        opponent = 3 - me

        # 1. Thắng ngay
        win_move = _find_winning_move(g, me, legal_moves)
        if win_move is not None:
            g.play(win_move)
            continue

        # 2. Chặn thua ngay
        block_move = _find_winning_move(g, opponent, legal_moves)
        if block_move is not None:
            g.play(block_move)
            continue

        # 3. Nước gần quân đã đặt (bán kính 1 ô)
        candidates = _get_neighbor_moves(g, legal_moves, radius=1)

        # 4. Chọn ngẫu nhiên trong tập ứng viên tốt
        chosen = rng.choice(candidates)
        g.play(chosen)

    return g.winner()


def epsilon_greedy_rollout(game, rng, epsilon=0.2):
    """[C - Bonus] Kết hợp rollout heuristic với xác suất khám phá ngẫu nhiên epsilon."""
    g = game.copy()
    while not g.is_terminal():
        legal_moves = g.legal_moves()
        if rng.random() < epsilon:
            chosen = rng.choice(legal_moves)
        else:
            me = g.current_player
            opponent = 3 - me
            chosen = _find_winning_move(g, me, legal_moves)
            if chosen is None:
                chosen = _find_winning_move(g, opponent, legal_moves)
            if chosen is None:
                chosen = rng.choice(_get_neighbor_moves(g, legal_moves, radius=1))
        g.play(chosen)
    return g.winner()

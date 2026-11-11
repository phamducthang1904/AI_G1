"""[A] Lớp Game dùng chung. Đây là INTERFACE mà cả nhóm gọi.

Quy ước (cả nhóm phải thống nhất, ghi lại trong README):
  - Quân: 1 và 2. Ô trống: 0. Người đi trước: 1.
  - Nước đi: số nguyên index = row * size + col.
  - MCTS cần copy() trước khi play() để không làm hỏng trạng thái gốc.
"""


class Game:
    EMPTY = 0

    def __init__(self, size=3, win_len=3):
        self.size = size
        self.win_len = win_len
        self.board = [self.EMPTY] * (size * size)
        self.current_player = 1        # người sắp đi
        self.last_move = None
        self.last_player = None        # người vừa đi

    # ---- tiện ích nhỏ (đã viết sẵn) ----
    def copy(self):
        g = Game(self.size, self.win_len)
        g.board = self.board[:]
        g.current_player = self.current_player
        g.last_move = self.last_move
        g.last_player = self.last_player
        return g

    def to_rc(self, move):
        return divmod(move, self.size)

    def __str__(self):
        sym = {0: ".", 1: "X", 2: "O"}
        rows = []
        for r in range(self.size):
            rows.append(" ".join(sym[self.board[r * self.size + c]] for c in range(self.size)))
        return "\n".join(rows)

    # ---- phần A cần viết ----
    def legal_moves(self):
        """Trả về list các index ô trống."""
        raise NotImplementedError

    def play(self, move):
        """Đặt quân của current_player vào ô `move`, rồi đổi lượt. Cập nhật last_move/last_player."""
        raise NotImplementedError

    def winner(self):
        """Trả về 1, 2 nếu có người đủ win_len quân thẳng hàng (ngang/dọc/chéo); ngược lại None.
        Gợi ý: chỉ cần kiểm tra quanh last_move cho nhanh (quan trọng với rollout)."""
        raise NotImplementedError

    def is_draw(self):
        raise NotImplementedError

    def is_terminal(self):
        """Đã có người thắng hoặc bàn đầy."""
        raise NotImplementedError

    def result_for(self, player):
        """1.0 nếu `player` thắng, 0.5 nếu hòa, 0.0 nếu thua (dùng khi backpropagation)."""
        raise NotImplementedError

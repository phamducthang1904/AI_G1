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
        moves = []

        for index, cell in enumerate(self.board):
            if cell == self.EMPTY:
                moves.append(index)
        return moves

    def play(self, move):
        if self.is_terminal():
            raise ValueError("Game is already over.")

        if type(move) is not int:
            raise TypeError("Move must be an integer index.") #nuoc di phai la so nguyen

        if move < 0 or move >= len(self.board):
            raise ValueError("Move index out of bounds.") #nuoc di ngoai ban co

        if self.board[move] != self.EMPTY:
            raise ValueError("Cell is already occupied.") #cell da co quan co roi

        self.board[move] = self.current_player

        self.last_move = move
        self.last_player = self.current_player

        self.current_player = 3 - self.current_player  #chuyen nguoi choi 1 hoac 2

    def winner(self):
        if self.last_move is None:
            return None #khong co nuoc di nao 

        row, col = self.to_rc(self.last_move)
        player = self.last_player

        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]  # doc, ngang, cheo xuoi, cheo nguoc

        for dr, dc in directions:
            count = 1

            for sign in (-1, 1): #kiem tra hai phia theo cung 1 duong
                r = row + sign * dr
                c = col + sign * dc

                while 0 <= r < self.size and 0 <= c < self.size:
                    index = r * self.size + c

                    if self.board[index] != player:
                        break

                    count += 1
                    r += sign * dr
                    c += sign * dc

            if count >= self.win_len:
                return player

        return None

    def is_draw(self):
        # Hòa khi bàn đã đầy và không có người thắng.
        return self.EMPTY not in self.board and self.winner() is None

    def is_terminal(self):
        # Ván kết thúc khi đã có người thắng hoặc bàn đầy.
        return self.winner() is not None or self.EMPTY not in self.board

    def result_for(self, player):
        # Điểm của player khi ván đã kết thúc: thắng 1, hòa 0.5, thua 0.
        if player not in (1, 2):
            raise ValueError("Player must be 1 or 2.")

        winner = self.winner()
        if winner is not None:
            return 1.0 if winner == player else 0.0
        if self.is_draw():
            return 0.5
        raise ValueError("The game has not finished yet.")

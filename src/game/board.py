"""[A] Trạng thái và luật chơi dùng chung.

Quân X là 1 và đi trước. Quân O là 2. Ô trống là 0.
Nước đi có chỉ số row * size + col, tính hàng và cột từ 0.
"""


class Game:
    """Bàn cờ vuông cần `win_len` quân liên tiếp để thắng."""

    EMPTY = 0

    def __init__(self, size=3, win_len=3):
        self.size = size
        self.win_len = win_len
        self.board = [self.EMPTY] * (size * size)
        self.current_player = 1        # người sắp đi
        self.last_move = None
        self.last_player = None        # người vừa đi

    def copy(self):
        """Sao chép bàn cờ và lượt đi để thử nước trên bản riêng."""
        game_copy = Game(self.size, self.win_len)
        game_copy.board = self.board[:]
        game_copy.current_player = self.current_player
        game_copy.last_move = self.last_move
        game_copy.last_player = self.last_player
        return game_copy

    def to_rc(self, move):
        """Đổi chỉ số ô thành cặp (hàng, cột) tính từ 0."""
        return divmod(move, self.size)

    def __str__(self):
        symbols = {0: ".", 1: "X", 2: "O"}
        rows = []
        for row in range(self.size):
            row_start = row * self.size
            rows.append(" ".join(symbols[self.board[row_start + col]] for col in range(self.size)))
        return "\n".join(rows)

    def legal_moves(self):
        """Liệt kê chỉ số các ô trống theo thứ tự trên bàn cờ."""
        moves = []

        for index, cell in enumerate(self.board):
            if cell == self.EMPTY:
                moves.append(index)
        return moves

    def play(self, move):
        """Đặt quân của người đang đi rồi chuyển lượt."""
        if self.is_terminal():
            raise ValueError("Game is already over.")

        if type(move) is not int:
            raise TypeError("Move must be an integer index.")

        if move < 0 or move >= len(self.board):
            raise ValueError("Move index out of bounds.")

        if self.board[move] != self.EMPTY:
            raise ValueError("Cell is already occupied.")

        self.board[move] = self.current_player

        self.last_move = move
        self.last_player = self.current_player

        self.current_player = 3 - self.current_player

    def winner(self):
        """Kiểm tra chuỗi qua nước vừa đi, trả quân thắng hoặc `None`."""
        if self.last_move is None:
            return None

        row, col = self.to_rc(self.last_move)
        player = self.last_player

        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]

        for row_step, col_step in directions:
            count = 1

            # Đếm ở cả hai phía vì nước vừa đi có thể nối hai đoạn.
            for sign in (-1, 1):
                scan_row = row + sign * row_step
                scan_col = col + sign * col_step

                while 0 <= scan_row < self.size and 0 <= scan_col < self.size:
                    index = scan_row * self.size + scan_col

                    if self.board[index] != player:
                        break

                    count += 1
                    scan_row += sign * row_step
                    scan_col += sign * col_step

            if count >= self.win_len:
                return player

        return None

    def is_draw(self):
        """Trả về True khi bàn đầy và không có người thắng."""
        return self.EMPTY not in self.board and self.winner() is None

    def is_terminal(self):
        """Trả về True khi đã có người thắng hoặc bàn đã đầy."""
        return self.winner() is not None or self.EMPTY not in self.board

    def result_for(self, player):
        """Trả điểm của ván đã kết thúc, với 1 cho thắng, 0.5 cho hòa, 0 cho thua."""
        if player not in (1, 2):
            raise ValueError("Player must be 1 or 2.")

        winner = self.winner()
        if winner is not None:
            return 1.0 if winner == player else 0.0
        if self.EMPTY not in self.board:
            return 0.5
        raise ValueError("The game has not finished yet.")

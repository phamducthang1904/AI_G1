"""[A] Bàn cờ demo dùng Tkinter.

Cần có: chọn chế độ (người-AI, AI-AI), chọn thuật toán và mức khó, nút ván mới,
hiện thời gian nghĩ + số nút đã duyệt, và (bonus) bảng W, N, W/N của MCTS.
"""

import tkinter as tk

from src.config import MAIN_SIZE, MAIN_WIN
from src.game.board import Game


class BoardView(tk.Canvas):
    cell_size = 48
    margin = 24
    board_top = 94
    symbols = {1: "X", 2: "O"}

    def __init__(self, parent, game):
        self.game = game
        self.board_size = game.size * self.cell_size
        super().__init__(
            parent,
            width=self.board_size + 2 * self.margin,
            height=self.board_top + self.board_size + self.margin,
            background="#f4f7fb",
            highlightthickness=0,
        )
        self.bind("<Button-1>", self._play_at)
        self._draw()

    def _play_at(self, event):
        x = event.x - self.margin
        y = event.y - self.board_top
        if not (0 <= x < self.board_size and 0 <= y < self.board_size):
            return

        row, col = y // self.cell_size, x // self.cell_size
        move = row * self.game.size + col
        if self.game.is_terminal() or self.game.board[move] != self.game.EMPTY:
            return

        self.game.play(move)
        self._draw()

    def _draw(self):
        self.delete("all")
        self.create_text(
            self.margin, 22, anchor="nw", text=f"{self.game.win_len} in a row to win",
            font=("Segoe UI", 17, "bold"), fill="#15233b",
        )

        winner = self.game.winner()
        if winner is not None:
            status = f"{self.symbols[winner]} wins"
        elif self.game.is_draw():
            status = "Draw"
        else:
            status = f"{self.symbols[self.game.current_player]} to move"
        self.create_text(
            self.margin, 58, anchor="nw", text=status, tags="status",
            font=("Segoe UI", 12), fill="#475772",
        )

        for move, player in enumerate(self.game.board):
            row, col = self.game.to_rc(move)
            x = self.margin + col * self.cell_size
            y = self.board_top + row * self.cell_size
            self.create_rectangle(
                x, y, x + self.cell_size, y + self.cell_size,
                fill="#ffffff", outline="#c9d4e4",
            )
            if player != self.game.EMPTY:
                self.create_text(
                    x + self.cell_size / 2, y + self.cell_size / 2,
                    text=self.symbols[player], font=("Segoe UI", 24, "bold"),
                    fill="#1b56b0" if player == 1 else "#ab4720",
                )


def main():
    root = tk.Tk()
    root.title("Tic-Tac-Toe")
    root.resizable(False, False)
    BoardView(root, Game(MAIN_SIZE, MAIN_WIN)).pack()
    root.mainloop()


if __name__ == "__main__":
    main()

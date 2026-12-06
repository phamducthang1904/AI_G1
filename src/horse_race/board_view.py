"""Bàn cờ bốn màu và vùng click của các quân đang đi được."""

import tkinter as tk

from .rules import HOME_LENGTH, TRACK_LENGTH, YARD, track_square


BOARD_SIZE = 15
CELL = 34
MARGIN = 12
BACKGROUND = "#F0F3F7"
INK = "#17263A"
BOARD_COLORS = (
    ("Đỏ", "#B52E4D", "#FBE1E8"),
    ("Vàng", "#946A00", "#FFEDB7"),
    ("Xanh dương", "#285ABA", "#DCE8FF"),
    ("Xanh lá", "#18765C", "#D7F3E9"),
)
PLAYER_SECTORS = (0, 2)


def rotate(row, col, quarter):
    for _ in range(quarter):
        row, col = col, BOARD_SIZE - 1 - row
    return row, col


TRACK_QUARTER = (
    *((6, col) for col in range(6)),
    *((row, 6) for row in range(5, -1, -1)),
    (0, 7),
)
TRACK_CELLS = tuple(rotate(row, col, side) for side in range(4) for row, col in TRACK_QUARTER)
HOME_CELLS = tuple(
    tuple(rotate(7, step, side) for step in range(1, HOME_LENGTH + 1)) for side in range(4)
)
YARD_CELLS = ((1, 1), (1, 4), (4, 1), (4, 4))


class BoardView(tk.Canvas):
    def __init__(self, parent, on_move):
        side = BOARD_SIZE * CELL + MARGIN * 2
        super().__init__(parent, width=side, height=side, background=BACKGROUND, highlightthickness=0)
        self.on_move = on_move

    def show(self, state, clickable=()):
        self.delete("all")
        self._draw_board()
        for player, horses in enumerate(state.horses):
            for horse, position in enumerate(horses):
                enabled = player == state.player and horse in clickable
                self._draw_horse(player, horse, position, enabled)

    def _draw_board(self):
        for side, (label, color, tint) in enumerate(BOARD_COLORS):
            corner_a = rotate(0, 0, side)
            corner_b = rotate(5, 5, side)
            top, bottom = sorted((corner_a[0], corner_b[0]))
            left, right = sorted((corner_a[1], corner_b[1]))
            x, y = self._origin(top, left)
            x2, y2 = self._origin(bottom + 1, right + 1)
            self.create_rectangle(x, y, x2, y2, fill=tint, outline="")
            self.create_rectangle(x + 17, y + 17, x2 - 17, y2 - 17, fill="#FFFFFF", outline="")
            title = label.upper() if side in PLAYER_SECTORS else f"{label.upper()} · TRỐNG"
            self.create_text((x + x2) / 2, (y + y2) / 2, text=title, fill=color,
                             font=("Segoe UI", 10, "bold"))

        for row, col in TRACK_CELLS:
            self._draw_cell(row, col, "#FFFFFF")

        x, y = self._origin(6, 6)
        x2, y2 = self._origin(9, 9)
        center = ((x + x2) / 2, (y + y2) / 2)
        corners = [(x, y), (x2, y), (x2, y2), (x, y2)]
        for side in range(4):
            before, after = corners[side], corners[(side + 1) % 4]
            self.create_polygon(*before, *after, *center, fill=BOARD_COLORS[(side + 1) % 4][2])
        self.create_oval(center[0] - 15, center[1] - 15, center[0] + 15, center[1] + 15,
                         fill=INK, outline="#FFFFFF", width=2)
        self.create_text(*center, text="♞", fill="#FFFFFF", font=("Segoe UI Symbol", 16))

        for side, (_, color, tint) in enumerate(BOARD_COLORS):
            row, col = TRACK_CELLS[side * (TRACK_LENGTH // 4)]
            self._draw_cell(row, col, color, "▶▼◀▲"[side], "#FFFFFF")
            for step, (row, col) in enumerate(HOME_CELLS[side], start=1):
                self._draw_cell(row, col, tint, str(step), color)

    def _draw_cell(self, row, col, fill, label="", color=INK):
        x, y = self._origin(row, col)
        self.create_rectangle(x, y, x + CELL, y + CELL, fill=fill, outline="#C7D1DE")
        if label:
            self.create_text(x + CELL / 2, y + CELL / 2, text=label, fill=color,
                             font=("Segoe UI", 10, "bold"))

    def _draw_horse(self, player, horse, position, enabled):
        side = PLAYER_SECTORS[player]
        _, color, tint = BOARD_COLORS[side]
        if position == YARD:
            row, col = rotate(*YARD_CELLS[horse], side)
        elif position < TRACK_LENGTH:
            row, col = TRACK_CELLS[track_square(player, position)]
        else:
            row, col = HOME_CELLS[side][position - TRACK_LENGTH]

        x, y = self._origin(row, col)
        tag = f"horse-{player}-{horse}"
        if enabled:
            self.create_oval(x + 1, y + 1, x + CELL - 1, y + CELL - 1,
                             fill="#FFD36A", outline="", tags=tag)
        self.create_oval(x + 5, y + 5, x + CELL - 5, y + CELL - 5,
                         fill=color, outline=tint, width=2, tags=tag)
        self.create_text(x + CELL / 2, y + CELL / 2, text=str(horse + 1),
                         font=("Segoe UI", 10, "bold"), fill="#FFFFFF", tags=tag)
        if enabled:
            self.tag_bind(tag, "<Button-1>", lambda _event, move=horse: self.on_move(move))

    def _origin(self, row, col):
        return MARGIN + col * CELL, MARGIN + row * CELL

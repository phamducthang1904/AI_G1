"""Mở bàn cờ bằng python -m src.horse_race.app."""

import logging
import random
import tkinter as tk
from collections import deque
from queue import Empty, SimpleQueue
from threading import Thread
from time import perf_counter
from tkinter import messagebox, ttk

from .board_view import BACKGROUND, BOARD_COLORS, INK, PLAYER_SECTORS, BoardView
from .mcts import RaceMCTSAgent
from .rules import DICE_FACES, FINISH, MAX_TURNS, YARD, RaceState
from .search import ExpectiminimaxAgent


HUMAN = "Người chơi"
CONTROLLERS = (HUMAN, "Minimax", "Alpha-Beta", "MCTS-UCT")
LEVELS = {"Nhanh": (1, 60), "Vừa": (2, 180), "Sâu": (3, 450)}
ROLLOUTS = ("Ngẫu nhiên", "Ưu tiên nước lợi")
PLAYER_NAMES = tuple(BOARD_COLORS[side][0] for side in PLAYER_SECTORS)
MUTED = "#506176"
ACCENT = "#17675B"


def make_agent(name, difficulty, rollout):
    depth, iterations = LEVELS[difficulty]
    if name == "MCTS-UCT":
        return RaceMCTSAgent(iterations=iterations, greedy_rollout=rollout == ROLLOUTS[1])
    return ExpectiminimaxAgent(depth=depth, alpha_beta=name == "Alpha-Beta")


def calculate_move(agent, state, results):
    """Chỉ tính trên trạng thái bất biến. Cập nhật Tkinter ở luồng chính."""
    try:
        start = perf_counter()
        move = agent.choose_move(state)
        elapsed = (perf_counter() - start) * 1000
        results.put((state, move, elapsed, agent.stats(), None))
    except Exception as error:
        results.put((state, None, 0, {}, error))


class RaceApp(tk.Frame):
    AI_DELAY = 300

    def __init__(self, parent, rng=None):
        super().__init__(parent, background=BACKGROUND, padx=16, pady=14)
        self.rng = rng if rng is not None else random.Random()
        self.pickers = [tk.StringVar(self, HUMAN), tk.StringVar(self, "Alpha-Beta")]
        self.difficulty = tk.StringVar(self, "Vừa")
        self.rollout = tk.StringVar(self, ROLLOUTS[0])
        self.status = tk.StringVar(self)
        self.die_text = tk.StringVar(self, "–")
        self.stats_text = tk.StringVar(self)
        self.history_text = tk.StringVar(self)
        self.history = deque(maxlen=3)
        self.results = SimpleQueue()
        self.search_running = False
        self.turn_timer = None

        self._build()
        self.new_game()

    def _build(self):
        tk.Label(self, text="Cờ cá ngựa", font=("Segoe UI", 25, "bold"),
                 background=BACKGROUND, foreground=INK).grid(row=0, column=0, sticky="w", padx=12)
        self.board = BoardView(self, self._human_move)
        self.board.grid(row=1, column=0, rowspan=2, sticky="n", pady=(8, 0))

        panel = tk.Frame(self, background="#FFFFFF", padx=15, pady=11,
                         highlightthickness=1, highlightbackground="#D6DEE8")
        panel.grid(row=0, column=1, rowspan=3, sticky="n", padx=(10, 0))
        panel.columnconfigure((0, 1), weight=1)

        for player, picker in enumerate(self.pickers):
            side = PLAYER_SECTORS[player]
            label, color, _ = BOARD_COLORS[side]
            self._option(panel, 0, player, label, picker, CONTROLLERS, color)
        self._option(panel, 2, 0, "Mức AI", self.difficulty, tuple(LEVELS))
        self._option(panel, 2, 1, "MCTS mô phỏng", self.rollout, ROLLOUTS)
        tk.Button(panel, text="Ván mới", command=self.new_game, relief="flat", bd=0,
                  background=INK, foreground="#FFFFFF", activebackground="#375372",
                  activeforeground="#FFFFFF", font=("Segoe UI", 10, "bold"),
                  pady=5).grid(row=4, column=0, sticky="ew", padx=(0, 4), pady=(10, 3))
        ttk.Button(panel, text="Luật chơi", command=self._show_rules).grid(
            row=4, column=1, sticky="ew", padx=(4, 0), pady=(10, 3),
        )
        self._label(panel, "Cài đặt áp dụng khi bấm Ván mới.", 5, color=MUTED)
        ttk.Separator(panel).grid(row=6, column=0, columnspan=2, sticky="ew", pady=9)

        self._label(panel, self.status, 7, font=("Segoe UI", 11, "bold"))
        dice_area = tk.Frame(panel, background="#FFFFFF")
        dice_area.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(7, 5))
        tk.Label(dice_area, textvariable=self.die_text, background="#E8F4F1", foreground=ACCENT,
                 font=("Segoe UI", 22, "bold"), width=3).pack(side="left")
        self.roll_button = tk.Button(
            dice_area, text="Gieo xúc xắc", command=self._human_roll, bd=0, relief="flat",
            background=ACCENT, foreground="#FFFFFF", activebackground="#0C5147",
            activeforeground="#FFFFFF", disabledforeground="#D3E5E2",
            font=("Segoe UI", 10, "bold"), pady=7,
        )
        self.roll_button.pack(side="left", fill="x", expand=True, padx=(8, 0))
        moves = tk.Frame(panel, background="#FFFFFF")
        moves.grid(row=9, column=0, columnspan=2, sticky="ew")
        self.horse_buttons = []
        for horse in range(4):
            button = ttk.Button(moves, text=f"Ngựa {horse + 1}", width=7,
                                command=lambda move=horse: self._human_move(move))
            button.pack(side="left", expand=True, fill="x", padx=2)
            self.horse_buttons.append(button)

        self._label(panel, self.stats_text, 10, color=MUTED, pady=(10, 0))
        ttk.Separator(panel).grid(row=11, column=0, columnspan=2, sticky="ew", pady=9)
        self._label(panel, "Diễn biến", 12, font=("Segoe UI", 10, "bold"))
        self._label(panel, self.history_text, 13, color=MUTED, pady=(3, 0))

    def _option(self, parent, row, col, label, variable, values, color=MUTED):
        tk.Label(parent, text=label, background="#FFFFFF", foreground=color,
                 font=("Segoe UI", 9, "bold")).grid(row=row, column=col, sticky="w", padx=3)
        ttk.Combobox(parent, textvariable=variable, values=values, state="readonly", width=14).grid(
            row=row + 1, column=col, sticky="ew", padx=3, pady=(2, 6),
        )

    def _label(self, parent, value, row, color=INK, font=("Segoe UI", 9), pady=0):
        text_option = {"text": value} if isinstance(value, str) else {"textvariable": value}
        tk.Label(parent, **text_option, background="#FFFFFF", foreground=color, font=font,
                 justify="left", wraplength=270).grid(
            row=row, column=0, columnspan=2, sticky="w", pady=pady,
        )

    def _show_rules(self):
        messagebox.showinfo(
            "Luật Cờ cá ngựa",
            "Đỏ và xanh dương chơi ở hai góc đối diện. Mỗi bên có bốn ngựa.\n\n"
            "Gieo 1 hoặc 6 để đưa một ngựa ra sân. Ngựa đang chạy đi đúng số nút. "
            "Quân đứng giữa sẽ cản đường. Dừng đúng ô địch để đá ngựa về sân. "
            "Nếu có nước đi sau khi gieo 6, bạn được gieo tiếp.\n\n"
            "Chạy hết vòng rồi đi đúng số bước vào làn đích. Xếp đủ ngựa ở ô 3, 4, 5, 6 để thắng. "
            f"Ván hòa sau {MAX_TURNS} lượt gieo nếu chưa bên nào thắng.",
            parent=self,
        )

    def new_game(self):
        if self.turn_timer is not None:
            self.after_cancel(self.turn_timer)
            self.turn_timer = None
        self.controllers = tuple(picker.get() for picker in self.pickers)
        self.game_difficulty = self.difficulty.get()
        self.game_rollout = self.rollout.get()
        self.state = RaceState()
        self.die_text.set("–")
        self.stats_text.set("Chưa có nước AI.")
        self.history.clear()
        self._record("Ván mới. Đỏ đi trước.")
        self._refresh()

    def _record(self, line):
        self.history.appendleft(line)
        self.history_text.set("\n".join(self.history))

    def _human_roll(self):
        if self.controllers[self.state.player] == HUMAN and not self.state.die and not self.state.is_terminal():
            self._roll()

    def _human_move(self, move):
        if self.controllers[self.state.player] == HUMAN and move in self.state.destinations():
            self._play(move)

    def _roll(self):
        player = self.state.player
        face = self.rng.choice(DICE_FACES)
        self.state = self.state.with_roll(face)
        self.die_text.set(str(face))
        if not self.state.die:
            self._record(f"{PLAYER_NAMES[player]} gieo {face}, nhường lượt.")
        self._refresh()

    def _play(self, move):
        before = self.state
        player = before.player
        self.state = before.play(move)
        end = self.state.horses[player][move]
        line = f"{PLAYER_NAMES[player]} đi ngựa {move + 1}"
        if before.horses[player][move] == YARD:
            line = f"{PLAYER_NAMES[player]} xuất ngựa {move + 1}"
        if before.horses[1 - player] != self.state.horses[1 - player]:
            line += " và đá ngựa đối thủ"
        elif before.horses[player][move] < FINISH <= end:
            line += " vào vùng đích"
        self._record(line + ".")
        self._refresh()

    def _refresh(self):
        state = self.state
        name = PLAYER_NAMES[state.player]
        controller = self.controllers[state.player]
        human = controller == HUMAN
        ended = state.is_terminal()
        moves = state.legal_moves() if human else ()
        self.board.show(state, moves)
        self.roll_button.configure(state="normal" if human and not ended and not state.die else "disabled")
        for horse, button in enumerate(self.horse_buttons):
            button.configure(state="normal" if horse in moves else "disabled")

        winner = state.winner()
        if winner is not None:
            self.status.set(f"{PLAYER_NAMES[winner]} thắng!")
        elif ended:
            self.status.set("Ván hòa.")
        elif human:
            self.status.set(f"{name}: chọn ngựa có viền vàng." if state.die else f"{name}: gieo xúc xắc.")
        else:
            action = "đang tính nước" if state.die else "chuẩn bị gieo"
            self.status.set(f"{name} · {controller} {action}.")
            if self.turn_timer is None and not self.search_running:
                self.turn_timer = self.after(self.AI_DELAY, self._ai_turn)

    def _ai_turn(self):
        self.turn_timer = None
        state = self.state
        if not state.die:
            self._roll()
            return
        agent = make_agent(self.controllers[state.player], self.game_difficulty, self.game_rollout)
        self.search_running = True
        Thread(target=calculate_move, args=(agent, state, self.results), daemon=True).start()
        self._poll_ai()

    def _poll_ai(self):
        try:
            state, move, elapsed, stats, error = self.results.get_nowait()
        except Empty:
            self.after(25, self._poll_ai)
            return

        self.search_running = False
        if state is not self.state:
            self._refresh()
            return
        if error is not None or move not in state.destinations():
            logging.error("AI Cờ cá ngựa: %s", error if error is not None else move)
            self.status.set("AI gặp lỗi. Bấm Ván mới để chơi lại.")
            return

        details = f"{PLAYER_NAMES[state.player]} · {elapsed:.1f} ms · {stats['nodes']:,} nút"
        if "iterations" in stats:
            details += f" · {stats['iterations']:,} mô phỏng"
        elif stats["cutoffs"]:
            details += f" · {stats['cutoffs']:,} lần cắt"
        self.stats_text.set(details)
        self._play(move)


def main():
    root = tk.Tk()
    root.title("Cờ cá ngựa · Hai người chơi")
    root.resizable(False, False)
    RaceApp(root).pack()
    root.mainloop()


if __name__ == "__main__":
    main()

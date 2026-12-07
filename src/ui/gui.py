"""[A] Giao diện chọn chế độ và chơi trên bàn cờ Tkinter."""

import logging
from queue import Empty, SimpleQueue
from threading import Thread
from time import perf_counter
import tkinter as tk
from tkinter import ttk

from src.agents.mcts.mcts import GuardedMCTSAgent, MCTSAgent
from src.agents.minimax import MinimaxAgent
from src.config import MAIN_SIZE, MAIN_WIN
from src.game.board import Game


BACKGROUND = "#f4f7fb"
TEXT = "#15233b"
MUTED = "#475772"
OUTLINE = "#c9d4e4"
BLUE = "#1b56b0"
ORANGE = "#ab4720"

HUMAN_VS_AI = "Human vs AI"
AI_VS_AI = "AI vs AI"
ALGORITHMS = ("Minimax", "Alpha-Beta", "MCTS")
DIFFICULTIES = ("Easy", "Normal", "Hard")
MAX_OPEN_CELLS_AT_DEPTH_THREE = 24
BOARD_OPTIONS = ("9x9 · five in a row", "3x3 · standard", "3x3 · minimax-guarded MCTS")


def _make_agent(algorithm, difficulty, game, tactical=False, guarded=False):
    level = DIFFICULTIES.index(difficulty)
    if algorithm == "MCTS":
        cls = GuardedMCTSAgent if guarded else MCTSAgent
        return cls(iterations=(100, 500, 1000)[level], tactical=tactical)

    depth = level + 1
    # Giữ lượt Hard trên bàn lớn trong thời gian phù hợp cho demo.
    if depth == 3 and len(game.legal_moves()) > MAX_OPEN_CELLS_AT_DEPTH_THREE:
        depth = 2
    alpha_beta = algorithm == "Alpha-Beta"
    return MinimaxAgent(depth=depth, alpha_beta=alpha_beta, move_ordering=alpha_beta)


def _choose_move(agent, position, result_queue):
    """Tính nước đi trên bản sao và gửi kết quả cho luồng giao diện."""
    try:
        started = perf_counter()
        move = agent.choose_move(position)
        elapsed_ms = (perf_counter() - started) * 1000
        mcts_moves = agent.root_stats() if isinstance(agent, MCTSAgent) else None
        node_count = agent.stats().get("nodes")
        result_queue.put((move, elapsed_ms, node_count, mcts_moves, None))
    except Exception as error:
        result_queue.put((None, None, None, None, error))


class BoardView(tk.Canvas):
    """Vẽ bàn cờ và chuyển vị trí click thành chỉ số ô."""

    board_width = 432
    margin = 24
    board_top = 94
    symbols = {1: "X", 2: "O"}

    def __init__(self, parent, game, on_move):
        self.game = game
        self.on_move = on_move
        self.cell_size = self.board_width // game.size
        self.board_size = game.size * self.cell_size
        super().__init__(
            parent,
            width=self.board_size + 2 * self.margin,
            height=self.board_top + self.board_size + self.margin,
            background=BACKGROUND,
            highlightthickness=0,
        )
        self.bind("<Button-1>", self._play_at)

    def _play_at(self, event):
        x = event.x - self.margin
        y = event.y - self.board_top
        if not (0 <= x < self.board_size and 0 <= y < self.board_size):
            return

        row, col = y // self.cell_size, x // self.cell_size
        self.on_move(row * self.game.size + col)

    def show(self, game, status):
        self.game = game
        self.cell_size = self.board_width // game.size
        self.board_size = game.size * self.cell_size
        self.delete("all")
        self.create_text(
            self.margin, 22, anchor="nw", text=f"{game.win_len} in a row to win",
            font=("Segoe UI", 17, "bold"), fill=TEXT,
        )
        self.create_text(
            self.margin, 58, anchor="nw", text=status,
            font=("Segoe UI", 12), fill=MUTED, tags="status",
        )

        for move, player in enumerate(game.board):
            row, col = game.to_rc(move)
            x = self.margin + col * self.cell_size
            y = self.board_top + row * self.cell_size
            self.create_rectangle(
                x, y, x + self.cell_size, y + self.cell_size,
                fill="#e9f1fe" if move == game.last_move else "#ffffff",
                outline=OUTLINE,
            )
            if player != game.EMPTY:
                self.create_text(
                    x + self.cell_size / 2, y + self.cell_size / 2,
                    text=self.symbols[player], font=("Segoe UI", min(54, self.cell_size // 2), "bold"),
                    fill=BLUE if player == 1 else ORANGE,
                )


class MatchView(tk.Frame):
    """Điều phối lượt chơi, cài đặt và số liệu của AI."""

    turn_delay = 220

    def __init__(self, parent):
        super().__init__(parent, background=BACKGROUND)
        self.mode = tk.StringVar(self, HUMAN_VS_AI)
        self.algorithms = {
            1: tk.StringVar(self, "Minimax"),
            2: tk.StringVar(self, "Alpha-Beta"),
        }
        self.difficulties = {
            1: tk.StringVar(self, "Easy"),
            2: tk.StringVar(self, "Normal"),
        }
        self.tactical = tk.BooleanVar(self, False)
        self.board_option = tk.StringVar(self, BOARD_OPTIONS[0])
        self.last_ai_move = tk.StringVar(self)
        self.ai_time = tk.StringVar(self)
        self.ai_nodes = tk.StringVar(self)
        self.game = Game(MAIN_SIZE, MAIN_WIN)
        self.turn_timer = None
        self.search_running = False

        self.board = BoardView(self, self.game, self._human_move)
        self.board.grid(row=0, column=0, sticky="n")
        self._build_ai_stats()
        sidebar = tk.Frame(self, background=BACKGROUND)
        sidebar.grid(row=0, column=1, rowspan=2, sticky="n", padx=(0, 24), pady=(24, 16))
        sidebar.columnconfigure(0, weight=1)
        self._build_settings(sidebar)
        self._build_mcts_stats(sidebar)
        self.new_game()

    def _build_ai_stats(self):
        panel = tk.Frame(self, background="white", highlightthickness=1,
                         highlightbackground=OUTLINE, padx=12, pady=8)
        panel.grid(row=1, column=0, sticky="ew", padx=self.board.margin, pady=(0, 24))
        for column, (label, value) in enumerate([
            ("Last AI move", self.last_ai_move),
            ("Think time", self.ai_time),
            ("Nodes", self.ai_nodes),
        ]):
            panel.columnconfigure(column, weight=1)
            tk.Label(panel, text=label, background="white", foreground=MUTED,
                     font=("Segoe UI", 9)).grid(row=0, column=column, sticky="w", padx=4)
            tk.Label(panel, textvariable=value, background="white", foreground=TEXT,
                     font=("Segoe UI", 10, "bold")).grid(row=1, column=column, sticky="w", padx=4)

    def _build_settings(self, sidebar):
        panel = tk.Frame(sidebar, background="white", highlightthickness=1,
                         highlightbackground=OUTLINE, padx=16, pady=14)
        panel.grid(row=0, column=0, sticky="ew")
        panel.columnconfigure(0, weight=1)
        tk.Label(panel, text="Match settings", background="white", foreground=TEXT,
                 font=("Segoe UI", 14, "bold")).grid(row=0, column=0, sticky="w")

        board_picker = ttk.Combobox(panel, textvariable=self.board_option, values=BOARD_OPTIONS,
                                    state="readonly", width=27)
        board_picker.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        mode_picker = self._add_option(panel, 2, "Play mode", self.mode, (HUMAN_VS_AI, AI_VS_AI))
        mode_picker.bind("<<ComboboxSelected>>", self._update_settings)

        self.player_labels = {}
        self.player_pickers = {}
        for player, row, color in ((1, 4, BLUE), (2, 9, ORANGE)):
            label = tk.Label(panel, background="white", foreground=color,
                             font=("Segoe UI", 10, "bold"))
            label.grid(row=row, column=0, sticky="w", pady=(16, 0))
            self.player_labels[player] = label
            self.player_pickers[player] = (
                self._add_option(panel, row + 1, "Algorithm", self.algorithms[player], ALGORITHMS),
                self._add_option(panel, row + 3, "Difficulty", self.difficulties[player], DIFFICULTIES),
            )

        tk.Checkbutton(
            panel, text="MCTS immediate win or block", variable=self.tactical,
            background="white", activebackground="white", foreground=TEXT,
            selectcolor="white", anchor="w", font=("Segoe UI", 9),
        ).grid(row=14, column=0, sticky="w", pady=(14, 0))
        tk.Button(
            panel, text="New Game", command=self.new_game,
            background=BLUE, foreground="white", activebackground="#154990",
            activeforeground="white", relief="flat", pady=7, font=("Segoe UI", 10, "bold"),
        ).grid(row=15, column=0, sticky="ew", pady=(10, 0))
        tk.Label(panel, text="Changes apply to the next game.", background="white",
                 foreground=MUTED, font=("Segoe UI", 9)).grid(row=16, column=0, sticky="w", pady=(6, 0))
        self._update_settings()

    def _build_mcts_stats(self, sidebar):
        self.mcts_panel = tk.Frame(sidebar, background="white", highlightthickness=1,
                                   highlightbackground=OUTLINE, padx=8, pady=8)
        self.mcts_panel.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        self.mcts_panel.columnconfigure(0, weight=1)
        self.mcts_title = tk.Label(self.mcts_panel, background="white", foreground=TEXT,
                                   font=("Segoe UI", 10, "bold"))
        self.mcts_title.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))

        columns = ("move", "W", "N", "W/N")
        self.mcts_table = ttk.Treeview(self.mcts_panel, columns=columns, show="headings",
                                       height=4, selectmode="none")
        for column, title, width in zip(columns, ("Row, col", "W", "N", "W/N"), (58, 40, 36, 48)):
            self.mcts_table.heading(column, text=title)
            self.mcts_table.column(column, width=width, minwidth=width, anchor="center")
        self.mcts_table.tag_configure("chosen", background="#e9f1fe", foreground=BLUE)
        self.mcts_table.grid(row=1, column=0, sticky="ew")
        scrollbar = ttk.Scrollbar(self.mcts_panel, orient="vertical", command=self.mcts_table.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.mcts_table.configure(yscrollcommand=scrollbar.set)

    def _show_mcts_moves(self, move_stats, symbol=None, chosen_move=None):
        """Thay toàn bộ bảng bằng số liệu của lượt MCTS vừa xong."""
        title = f"MCTS moves · {symbol}" if symbol else "MCTS moves"
        if symbol and not move_stats:
            title = f"Immediate win or block · {symbol}"
        self.mcts_title.configure(text=title)
        self.mcts_table.delete(*self.mcts_table.get_children())
        for stats in move_stats:
            move = stats["move"]
            row, col = self.game.to_rc(move)
            self.mcts_table.insert(
                "", "end", values=(f"{row + 1}, {col + 1}", f"{stats['W']:.1f}",
                                   stats["N"], f"{stats['win_rate']:.3f}"),
                tags=("chosen",) if move == chosen_move else (),
            )
        self.mcts_table.yview_moveto(0)

    def _add_option(self, panel, row, label, value, options):
        tk.Label(panel, text=label, background="white", foreground=MUTED,
                 font=("Segoe UI", 9)).grid(row=row, column=0, sticky="w", pady=(5, 1))
        picker = ttk.Combobox(panel, textvariable=value, values=options, state="readonly", width=21)
        picker.grid(row=row + 1, column=0, sticky="ew")
        return picker

    def _update_settings(self, _event=None):
        human = self.mode.get() == HUMAN_VS_AI
        self.player_labels[1].configure(text="X  ·  You" if human else "X  ·  AI")
        self.player_labels[2].configure(text="O  ·  AI")
        for picker in self.player_pickers[1]:
            picker.configure(state="disabled" if human else "readonly")

    def new_game(self):
        """Mở ván mới từ cấu hình đang chọn và xóa số liệu cũ."""
        if self.turn_timer is not None:
            self.after_cancel(self.turn_timer)
            self.turn_timer = None

        ai_players = (1, 2) if self.mode.get() == AI_VS_AI else (2,)
        self.ai_settings = {
            player: (self.algorithms[player].get(), self.difficulties[player].get())
            for player in ai_players
        }
        self.ai_tactical = self.tactical.get()      # chốt giá trị tùy chọn cho cả ván này
        option = self.board_option.get()
        self.ai_guarded = option == BOARD_OPTIONS[2]
        self.game = Game(MAIN_SIZE, MAIN_WIN) if option == BOARD_OPTIONS[0] else Game(3, 3)
        self.last_ai_move.set("No AI move yet")
        self.ai_time.set("—")
        self.ai_nodes.set("—")
        self._show_mcts_moves([])
        if any(algorithm == "MCTS" for algorithm, _ in self.ai_settings.values()):
            self.mcts_panel.grid()
        else:
            self.mcts_panel.grid_remove()
        self._show_turn()

    def _human_move(self, move):
        if self.game.current_player in self.ai_settings or self.game.is_terminal():
            return
        if self.game.board[move] == self.game.EMPTY:
            self.game.play(move)
            self._show_turn()

    def _show_turn(self):
        winner = self.game.winner()
        player = self.game.current_player
        symbol = self.board.symbols[player]
        if winner is not None:
            status = f"{self.board.symbols[winner]} wins"
        elif self.game.is_draw():
            status = "Draw"
        elif player in self.ai_settings:
            algorithm, _ = self.ai_settings[player]
            status = f"{symbol} · {algorithm} is thinking"
            if not self.search_running and self.turn_timer is None:
                self.turn_timer = self.after(self.turn_delay, self._start_ai_turn)
        else:
            status = f"Your turn · {symbol}"
        self.board.show(self.game, status)

    def _start_ai_turn(self):
        self.turn_timer = None
        game = self.game
        algorithm, difficulty = self.ai_settings[game.current_player]
        agent = _make_agent(algorithm, difficulty, game, self.ai_tactical, self.ai_guarded)
        result_queue = SimpleQueue()
        self.search_running = True
        Thread(target=_choose_move, args=(agent, game.copy(), result_queue), daemon=True).start()
        self._finish_ai_turn(game, result_queue)

    def _finish_ai_turn(self, game_at_start, result_queue):
        """Nhận nước đi đã tính và cập nhật đúng ván đang hiển thị."""
        try:
            move, elapsed_ms, node_count, mcts_moves, error = result_queue.get_nowait()
        except Empty:
            self.after(25, self._finish_ai_turn, game_at_start, result_queue)
            return

        self.search_running = False
        if game_at_start is not self.game:
            self._show_turn()
            return

        game = self.game
        if error is not None or move not in game.legal_moves():
            logging.error("AI move failed: %s", error if error is not None else move)
            self.board.show(game, "AI move failed. Start a new game.")
            return

        player = game.current_player
        symbol = self.board.symbols[player]
        algorithm, _ = self.ai_settings[player]
        game.play(move)
        self.last_ai_move.set(f"{symbol} · {algorithm}")
        self.ai_time.set(f"{elapsed_ms:.1f} ms")
        count_label = "in tree" if algorithm == "MCTS" else "visited"
        self.ai_nodes.set(f"{node_count:,} {count_label}" if node_count is not None else "—")
        if mcts_moves is not None:
            self._show_mcts_moves(mcts_moves, symbol, move)

        self._show_turn()


def main():
    root = tk.Tk()
    root.title("Tic-Tac-Toe")
    root.resizable(False, False)
    MatchView(root).pack()
    root.mainloop()


if __name__ == "__main__":
    main()

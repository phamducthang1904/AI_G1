# Tic-Tac-Toe 5 quân: Minimax, Alpha-Beta, MCTS-UCT

Bài tập lớn môn AI. Hạn nộp 10/12/2026.

## Phân công
| Thành viên | Phần chính | File chính |
|---|---|---|
| A | Luật chơi, Minimax/Alpha-Beta, giao diện | `src/game/`, `src/agents/minimax.py`, `src/agents/heuristic.py`, `src/ui/` |
| B | MCTS-UCT, thực nghiệm, phân tích toán | `src/agents/mcts/node.py`, `mcts.py`, `experiments/exp_c_values.py`, `exp_n_vs_winrate.py` |
| C | Rollout heuristic, so sánh, report IEEE | `src/agents/mcts/rollout.py`, `src/utils/metrics.py`, `experiments/arena.py`, `plots.py`, `report/` |

## Interface Game

Import và tạo bàn cờ:

```python
from src.game.board import Game

game = Game(size=3, win_len=3)
```

- `size`: số hàng và số cột. Ví dụ `size=3` là bàn 3×3.
- `win_len`: số quân liên tiếp cần có để thắng.
- Ô trống là `0`, quân X là `1`, quân O là `2`. X đi trước.
- Nước đi là số nguyên `row * size + col`, với hàng và cột tính từ 0.

Các hàm chính:

- `game.legal_moves()`: trả về danh sách chỉ số các ô trống.
- `game.play(move)`: đánh vào ô `move`, cập nhật lượt chơi. Báo lỗi nếu nước đi không hợp lệ hoặc ván đã kết thúc.
- `game.copy()`: tạo bản sao độc lập của bàn cờ.
- `game.winner()`: trả về `1` hoặc `2` nếu có người thắng; trả `None` nếu chưa có người thắng.
- `game.is_draw()`: trả `True` nếu bàn đầy và không có người thắng.
- `game.is_terminal()`: trả `True` nếu ván đã kết thúc.
- `game.result_for(player)`: khi ván kết thúc, trả `1.0` nếu player thắng, `0.5` nếu hòa, `0.0` nếu thua; báo lỗi nếu ván chưa kết thúc.

`game.current_player` là người **sắp đi**. Khi AI muốn thử nước đi, hãy dùng `copy()` trước để tránh thay đổi bàn cờ gốc..

## Chạy (từ thư mục gốc của repo)
```bash
pip install -r requirements.txt
pytest
python -m experiments.exp_c_values
python -m src.ui.gui
```

## Quy ước Git
- Mỗi người một nhánh: `a-game`, `b-mcts`, `c-rollout`; merge vào `main` qua pull request.
- Đóng băng code chính ngày 06/12.

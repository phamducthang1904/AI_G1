# Tic-Tac-Toe 5 quân: Minimax, Alpha-Beta, MCTS-UCT

Bài tập lớn môn AI. Hạn nộp 10/12/2026.

## Phân công
| Thành viên | Phần chính | File chính |
|---|---|---|
| A | Luật chơi, Minimax/Alpha-Beta, giao diện | `src/game/`, `src/agents/minimax.py`, `src/agents/heuristic.py`, `src/ui/` |
| B | MCTS-UCT, thực nghiệm, phân tích toán | `src/agents/mcts/node.py`, `mcts.py`, `experiments/exp_c_values.py`, `exp_n_vs_winrate.py` |
| C | Rollout heuristic, so sánh, report IEEE | `src/agents/mcts/rollout.py`, `src/utils/metrics.py`, `experiments/arena.py`, `plots.py`, `report/` |

## Interface Game (A điền chi tiết sau khi viết xong)
- Quân 1 và 2, ô trống 0, người đi trước là 1. Nước đi là index `row * size + col`.
- `legal_moves()`, `play(move)`, `copy()`, `winner()`, `is_terminal()`, `result_for(player)`.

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

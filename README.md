# Tic-Tac-Toe 5 quân với Minimax, Alpha-Beta và MCTS-UCT

Bài tập lớn môn AI của nhóm 1. Hạn nộp 10/12/2026. [Báo cáo IEEE (PDF)](report/main.pdf)

[Video demo](results/demo/demo.mp4) · [Ảnh 9×9](results/demo/human-vs-mcts.png) · [Ảnh ván 3×3](results/demo/ai-vs-ai-guarded.png)

## Cài đặt và chạy

Yêu cầu Python 3.11 trở lên với Tkinter. Bản cài Python tiêu chuẩn cho Windows có tùy chọn Tcl/Tk. Trên Linux, có thể cần gói `python3-tk` của hệ điều hành.

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.ui.gui
```

Chọn bàn 9×9 hoặc 3×3, chế độ người đấu AI hoặc AI đấu AI, thuật toán và độ khó, rồi bấm **New Game**. Ứng dụng hiển thị thời gian, số nút và bảng `W`, `N`, `W/N` khi MCTS dựng cây. Tích **MCTS immediate win or block** để đi tắt nếu có nước thắng ngay hoặc đúng một nước chặn thua. Tùy chọn **3x3 · minimax-guarded MCTS** lọc nước bằng Minimax chính xác và bảo đảm MCTS hòa hoặc thắng từ bàn trống khi giữ một trong hai bên. MCTS thuần có thể thua ở ngân sách hữu hạn.

## Thực nghiệm và báo cáo

`results/csv/` chứa kết quả từng ván, seed, bên đi trước và số liệu tổng hợp. Bộ chính thức có 5.200 ván ở 104 cấu hình. Mỗi cấu hình gồm 50 ván và đổi lượt đi trước. Thí nghiệm chọn nước còn có 2.000 lần tìm kiếm ghép cặp cho mỗi mức iteration.

| Lệnh từ thư mục gốc | Kết quả |
|---|---|
| `python -m experiments.exp_minimax_vs_ab` | So sánh số nút ở cùng thế cờ và độ sâu |
| `python -m experiments.exp_mcts_correctness --workers 6` | MCTS đấu Alpha-Beta tối ưu và Random trên 3×3 |
| `python -m experiments.exp_c_values --workers 6` | Khảo sát 4 giá trị c, 5 ngân sách và 2 kích thước bàn |
| `python -m experiments.exp_n_vs_winrate --workers 6` | So sánh N với W/N trên cùng cây và qua đối đầu |
| `python -m experiments.exp_rollout --workers 6` | So sánh rollout heuristic và ε-greedy với random |
| `python -m experiments.exp_bonus_variants --workers 6` | Bỏ căn, thay logarit bằng số lượt thăm, giảm c theo vòng lặp |
| `python -m experiments.exp_improvements --workers 6` | UCB1-Tuned, progressive bias và đối chứng c thấp |
| `python -m experiments.exp_guarded --workers 4` | Duyệt mọi nước đối phương và kiểm tra hai trận đối đầu của chế độ có Minimax |
| `python -m experiments.make_report_tables` | Kiểm tra dữ liệu chính thức và sinh bảng LaTeX, biểu đồ |

Để chạy thử một cấu hình và ghi vào `results/quick/`, dùng `python -m experiments.exp_rollout --quick --board small --games 2 --iterations 100`. Khi chạy khảo sát c hoặc rollout theo từng bàn và iteration, CSV chính thức chỉ thay các cấu hình vừa chạy. Dùng cờ `--quick` cho các lượt chạy ít ván để giữ nguyên bộ dữ liệu báo cáo.

Các lệnh dùng Python ngay sau khi cài đặt. Có thể biên dịch bộ tăng tốc cho thí nghiệm 3×3 và 9×9 bằng `python -m experiments.native --compiler <đường-dẫn>` với Clang, GCC hoặc Zig trên hệ thống 64-bit. Thư viện nằm trong `.build/`. Đặt biến môi trường `AI_G1_PYTHON_ONLY=1` để chạy bằng Python khi thư viện đã có. Kết quả chính thức dùng bộ tăng tốc cho các trận MCTS và dùng Python cho chế độ Minimax lọc nước. Thời gian đo phụ thuộc máy, trình biên dịch và số tiến trình. Xem [hướng dẫn biên dịch báo cáo](report/README.md).

## Giao diện của lớp Game

```python
from src.game.board import Game

game = Game(size=9, win_len=5)
game.play(40)
```

- `0` là ô trống, `1` là quân X, `2` là quân O. X đi trước. Chỉ số ô là `row * size + col`, tính từ 0.
- `game.current_player` là người sắp đi. `legal_moves()` liệt kê các ô trống. `play(move)` đặt quân và đổi lượt, báo lỗi nếu nước đi sai hoặc ván kết thúc.
- `copy()` tạo bàn độc lập để AI thử nước. `winner()` trả về quân thắng hoặc `None`. `is_draw()` và `is_terminal()` kiểm tra kết thúc.
- `result_for(player)` trả về `1.0` (thắng), `0.5` (hòa) hoặc `0.0` (thua) sau khi ván kết thúc.

## Phân công

| Thành viên | Phần chính |
|---|---|
| A | Luật chơi, Minimax/Alpha-Beta và giao diện |
| B | MCTS-UCT, thực nghiệm và phân tích toán |
| C | Rollout heuristic, so sánh và báo cáo IEEE |

Các nhánh làm việc của nhóm là `a-game`, `b-mcts` và `c-rollout`. Nhóm tích hợp qua pull request vào `main`.

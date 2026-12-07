# Tic-Tac-Toe 5 quân với Minimax, Alpha-Beta và MCTS-UCT

Bài tập lớn môn AI của nhóm 1. Hạn nộp 10/12/2026. [Mã nguồn báo cáo IEEE](report/main.tex)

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

`results/csv/` chứa kết quả từng ván, seed, bên đi trước và số liệu tổng hợp. Phần cờ ba/năm quân có 5.200 ván ở 104 cấu hình. Phần Cờ cá ngựa có thêm 100 ván ở hai cấu hình. Mỗi cấu hình gồm 50 ván và đổi bên đi trước. Thí nghiệm chọn nước trên bàn 3×3 còn có 2.000 lần tìm kiếm ghép cặp cho mỗi mức iteration.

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
| `python -m experiments.exp_horse_race --workers 6` | Chạy 100 ván Cờ cá ngựa và so sánh số nút trước, sau cắt tỉa trên 25 thế cờ |

Để chạy thử một cấu hình và ghi vào `results/quick/`, dùng `python -m experiments.exp_rollout --quick --board small --games 2 --iterations 100`. Khi chạy khảo sát c hoặc rollout theo từng bàn và iteration, CSV chính thức chỉ thay các cấu hình vừa chạy. Dùng cờ `--quick` cho các lượt chạy ít ván để giữ nguyên bộ dữ liệu báo cáo.

Các thí nghiệm chạy bằng Python sau khi cài đặt thư viện. Bộ CSV trong repo ghi lại kết quả của đợt đo trước, trong đó các loạt MCTS chính đã dùng bản tăng tốc bằng C. Để công bố số đo thuần Python, chạy lại các loạt này rồi tạo lại bảng, biểu đồ và PDF. [Hướng dẫn biên dịch báo cáo](report/README.md)

Để đo lại 5.100 ván bằng Python, chạy lần lượt sáu lệnh trong bảng từ `exp_mcts_correctness` đến `exp_improvements`. Giữ mặc định 50 ván mỗi cấu hình và ghi lại CPU, phiên bản Python cùng số tiến trình thực tế. So sánh kết quả với CSV cũ trước khi cập nhật nhận xét trong báo cáo. Loạt MCTS có bộ lọc Minimax và loạt Cờ cá ngựa đã dùng Python.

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

## Bonus Cờ cá ngựa

Mục **Vietnamese Horse Race (Bonus Task 2)** trình bày luật, mô hình AI, kết quả đối đầu và giới hạn của thí nghiệm. [Mã nguồn mục Bài 2](report/sections/horse_race.tex) · [Nhật ký 100 ván](results/csv/horse_race_games.csv) · [25 thế cờ so sánh cắt tỉa](results/csv/horse_race_pruning.csv)

Chạy từ thư mục gốc `python -m src.horse_race.app`. Chọn người chơi hoặc AI cho hai bên Đỏ
và Xanh dương, sau đó bấm **Ván mới**. Bàn hiển thị đủ bốn màu, hai góc còn lại để trống.
Đến lượt, gieo xúc xắc rồi bấm ngựa có viền vàng trên bàn hoặc dùng nút **Ngựa 1–4**.

Bản này dùng một xúc xắc. Gieo 1 hoặc 6 được xuất ngựa. Ngựa trên đường đi đúng số bước,
bị quân đứng giữa cản và có thể đá đối thủ khi dừng đúng ô. Gieo 6 và đi được thì được gieo
tiếp. Nếu hết nước hợp lệ thì chuyển bên. Sau một vòng, ngựa tiến vào làn đích bằng số bước
chính xác. Đủ bốn ngựa ở các ô đích 3–6 thì thắng. Ván hòa sau 500 lượt gieo nếu chưa có bên thắng.

| File | Nội dung |
|---|---|
| `src/horse_race/rules.py` | Trạng thái, gieo xúc xắc, nước hợp lệ và kết quả ván. |
| `src/horse_race/search.py` | Minimax mở rộng (Expectiminimax), Alpha-Beta với cận ở nút xác suất và hàm lượng giá. |
| `src/horse_race/mcts.py` | MCTS-UCT lấy mẫu mặt xúc xắc, có rollout ngẫu nhiên hoặc ưu tiên nước lợi. |
| `src/horse_race/app.py`, `board_view.py` | Giao diện Tkinter, điều phối lượt và số liệu AI. |

Minimax và Alpha-Beta dùng cùng hàm lượng giá. Mỗi mặt xúc xắc có xác suất 1/6.
MCTS-UCT dùng UCT tại nút chọn ngựa và lấy mẫu đều tại nút gieo. Mỗi rollout chạy tối đa
32 lượt gieo tiếp theo rồi dùng hàm lượng giá nếu ván còn tiếp. Ba mức AI tương ứng
độ sâu 1/2/3 hoặc 60/180/450 vòng mô phỏng. Giao diện hiển thị thời gian tính, số nút,
và số vòng mô phỏng hoặc số lần cắt tỉa nếu có.

## Phân công

| Thành viên | Phần chính |
|---|---|
| A | Luật chơi, Minimax/Alpha-Beta và giao diện |
| B | MCTS-UCT, thực nghiệm và phân tích toán |
| C | Rollout heuristic, so sánh và báo cáo IEEE |

Các nhánh làm việc của nhóm là `a-game`, `b-mcts` và `c-rollout`. Nhóm tích hợp qua pull request vào `main`.

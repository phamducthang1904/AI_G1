# Phần report của B (tuần 4)

Các file `.tex` trong thư mục này là phần viết của B, bằng tiếng Anh, để ghép vào `report/main.tex`:

| File | Chèn vào mục nào của main.tex | Nội dung |
|---|---|---|
| `uct_theory.tex` | Methods, `\subsection{MCTS with UCT}` (thay mục rỗng) | Cơ sở toán của UCT: bandit, Hoeffding, UCB1, vì sao căn bậc hai và ln, ý nghĩa của c, ví dụ tính tay |
| `uct_improvements.tex` | Methods hoặc Results (bonus) | UCB1-Tuned và thiên lệch heuristic, kết quả so với UCT chuẩn |
| `results_mcts.tex` | Results, `\subsection{MCTS-UCT}` | Bảng thắng/hòa/thua, đồ thị theo c, bảng W, N, W/N |
| `discussion_n_vs_wn.tex` | Discussion | Vì sao chọn N lớn nhất thay vì W/N |
| `refs_B.tex` | trong `thebibliography` | 4 mục tài liệu tham khảo (Auer 2002, Kocsis 2006, Browne 2012, Chaslot 2008) |

Cách ghép: trong `main.tex` thêm `\usepackage{graphicx,amsmath,booktabs}` (đã có), rồi ở đúng mục dùng
`\input{sections/<tên file>}`. `\input{tables/...}` và `\includegraphics{../results/figures/...}` tính từ thư mục `report/`.
Mục `Methods > MCTS with UCT` của `main.tex` đã có dòng `\subsection{MCTS with UCT}`; `uct_theory.tex` tự có dòng đó,
nên xóa dòng cũ để không bị trùng.

## Sinh lại bảng khi có số liệu mới

```powershell
python -m experiments.make_report_tables
```

Các bảng trong `report/tables/` được sinh từ `results/csv/`, nên mỗi lần chạy lại thí nghiệm hãy chạy lệnh này.

## Việc cần làm lại sau khi chạy đủ 50 ván trên bàn 9x9

1. Chạy `exp_c_values --board main` đủ 50 ván và 5 mức iteration (hiện chỉ có 10 ván, 4 mức).
2. Chạy `make_report_tables`, rồi đọc lại đoạn "Effect of c" cho bàn 9x9 trong `results_mcts.tex`
   (đang có dòng `% TODO(B)`), viết lại theo kết quả thật. Đừng khẳng định giá trị c tốt nhất trước khi có số liệu đủ.
3. Đối chiếu mọi con số trong văn bản với CSV (lộ trình tuần 5: "Đối chiếu số liệu").

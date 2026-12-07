# Các phần về MCTS trong báo cáo

`report/main.tex` đã nhập các phần sau:

| Tệp | Nội dung |
|---|---|
| `uct_theory.tex` | UCB1, UCT và ví dụ tính điểm |
| `setup.tex` | Rollout, chế độ Minimax lọc nước, cách đo |
| `results_mcts.tex` | Kiểm chứng không thua, khảo sát c và so sánh rollout |
| `discussion_n_vs_wn.tex` | So sánh quy tắc chọn theo N và W/N |
| `uct_improvements.tex` | Ba biến thể UCT, UCB1-Tuned và progressive bias |
| `refs_B.tex` | Tài liệu tham khảo |

Từ thư mục gốc, chạy `python -m experiments.make_report_tables` để sinh lại toàn bộ bảng từ CSV. Hướng dẫn biên dịch nằm trong [README báo cáo](../README.md).

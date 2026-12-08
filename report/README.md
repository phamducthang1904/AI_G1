# Báo cáo IEEE

Mã nguồn báo cáo nằm trong [main.tex](main.tex) và thư mục `sections/`.

Mục **Vietnamese Horse Race (Bonus Task 2)** trình bày mô hình xúc xắc, hai thuật toán tìm kiếm, 100 ván đối đầu và 25 thế cờ kiểm tra cắt tỉa. [Mã nguồn của mục Bài 2](sections/horse_race.tex) · [Kết quả từng ván](../results/csv/horse_race_games.csv)

Bộ CSV dùng dữ liệu Codex Cloud cho 5.100 ván MCTS và giữ dữ liệu gốc cho Minimax-guarded, so sánh Minimax/Alpha-Beta và Cờ cá ngựa. Xem môi trường đo và phạm vi từng nhóm số liệu trong `sections/setup.tex`.

Từ thư mục gốc, chạy `python -m experiments.make_report_tables` để kiểm tra dữ liệu của 5.200 ván cờ ba/năm quân và 100 ván Cờ cá ngựa, rồi sinh lại bảng và biểu đồ. Để chơi lại hai loạt đấu Cờ cá ngựa với cùng seed, chạy `python -m experiments.exp_horse_race --workers 6` trước khi tạo bảng. Thời gian đo có thể thay đổi theo máy. Sau đó biên dịch trong thư mục `report/`.

```powershell
Set-Location report
tectonic main.tex
```

Có thể thay Tectonic bằng XeLaTeX, chạy hai lần để cập nhật tham chiếu. Trên Overleaf, giữ nguyên cấu trúc repo để các đường dẫn hình dùng được và chọn `report/main.tex` làm tài liệu chính. Nếu chạy XeLaTeX trên máy riêng, mở terminal tại `report/` để đường dẫn đến hình và bảng chính xác. Mã nguồn dùng IEEEtran.

# Báo cáo IEEE

Mở [báo cáo PDF](main.pdf) hoặc chỉnh nội dung trong [main.tex](main.tex) và thư mục `sections/`.

Từ thư mục gốc, chạy `python -m experiments.make_report_tables` để đối chiếu 5.200 dòng kết quả từng ván với CSV tổng hợp và sinh lại bảng, biểu đồ. Sau đó biên dịch trong thư mục `report/`.

```powershell
Set-Location report
tectonic main.tex
```

Có thể thay Tectonic bằng XeLaTeX, chạy hai lần để cập nhật tham chiếu. Trên Overleaf, giữ nguyên cấu trúc repo để các đường dẫn hình dùng được và chọn `report/main.tex` làm tài liệu chính. Nếu chạy XeLaTeX trên máy riêng, mở terminal tại `report/` để đường dẫn đến hình và bảng chính xác. Mã nguồn dùng IEEEtran.

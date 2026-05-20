# Weather Dashboard - Tích hợp từng phần

Bài này giữ nguyên file API `writeExcel.py`, không chỉnh sửa nội dung API.

## Cấu trúc

- `writeExcel.py`: file API gốc, giữ nguyên.
- `api_runner.py`: file trung gian để chạy API gốc và đọc CSV.
- `nguoi2_dashboard.py`: phần Người 2 - giao diện dashboard.
- `nguoi3_forecast_chart.py`: phần Người 3 - forecast và biểu đồ.
- `main.py`: gom tất cả các phần vào cùng một giao diện.

## Biểu đồ mới

- Trục X bắt đầu từ `Điểm 1`.
- `Độ ẩm (%)`: hiển thị bằng biểu đồ cột.
- `Nhiệt độ (°C)`: hiển thị bằng biểu đồ đường.
- `Sức gió (m/s)`: hiển thị bằng biểu đồ đường nét đứt.
- Chú thích biểu đồ nằm bên ngoài, phía bên phải.

## Cách chạy

```bash
pip install -r requirements.txt
python main.py
```

## Ghi chú

File API gốc tạo ra CSV `danhsachtt5ngay.csv`; giao diện đọc CSV này để hiển thị dashboard và biểu đồ.


## Cập nhật mới
- Đã loại bỏ danh sách thành phố đã nhập.
- Biểu đồ có tooltip: rê chuột vào cột độ ẩm hoặc điểm nhiệt độ/sức gió để xem giá trị.
- Chú thích biểu đồ vẫn nằm bên ngoài phía bên phải.

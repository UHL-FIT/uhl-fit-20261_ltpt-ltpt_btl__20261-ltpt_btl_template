"""
Bài hoàn chỉnh: Dashboard + Forecast + Biểu đồ
Yêu cầu chính:
- Giữ nguyên file API writeExcel.py.
- Tích hợp từng phần Người 2 và Người 3 vào cùng một bài.
- Biểu đồ bắt đầu từ Điểm 1.
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from api_runner import fetch_today_cities_vn, run_original_api
from nguoi2_dashboard import DashboardFrame
from nguoi3_forecast_chart import ForecastChartFrame

VN_CITIES = [
    "Hanoi",
    "Ho Chi Minh",
    "Da Nang",
    "Hai Phong",
    "Can Tho",
    "Nha Trang",
    "Hue",
    "Vung Tau",
    "Bien Hoa",
    "Buon Ma Thuot",
    "Rach Gia",
    "Phan Thiet",
    "Quang Ninh",
]


class WeatherApp(tk.Tk):
    def __init__(self):
        """Khởi tạo cửa sổ chính và các thành phần giao diện."""
        super().__init__()
        self.title("Weather Dashboard - Tích hợp từng phần")
        self.geometry("1050x760")
        self.minsize(950, 650)

        self.city_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Nhập thành phố rồi bấm Lấy dữ liệu API")

        self._build_header()
        self._build_content()

    def _build_header(self):
        """Tạo phần đầu của ứng dụng chứa ô nhập và nút điều khiển."""
        header = ttk.Frame(self, padding=12)
        header.pack(fill="x")

        ttk.Label(header, text="Weather Dashboard", font=("Arial", 20, "bold")).pack(anchor="w")

        input_row = ttk.Frame(header)
        input_row.pack(fill="x", pady=(12, 0))

        ttk.Label(input_row, text="Thành phố:").pack(side="left")
        city_entry = ttk.Entry(input_row, textvariable=self.city_var, width=30)
        city_entry.pack(side="left", padx=8)
        city_entry.bind("<Return>", lambda event: self.load_weather())

        self.get_button = ttk.Button(input_row, text="Lấy dữ liệu API", command=self.load_weather)
        self.get_button.pack(side="left")

        self.reset_button = ttk.Button(input_row, text="Dùng lại", command=self.reset_app)
        self.reset_button.pack(side="left", padx=8)

        self.help_button = ttk.Button(input_row, text="Hướng dẫn", command=self.show_help_form)
        self.help_button.pack(side="left", padx=8)

        self.today_button = ttk.Button(input_row, text="Danh sách thời tiết - hôm nay", command=self.show_today_cities)
        self.today_button.pack(side="left", padx=8)

        ttk.Label(input_row, textvariable=self.status_var).pack(side="left", padx=12)

    def _build_content(self):
        """Tạo phần nội dung chính gồm dashboard và biểu đồ forecast."""
        content = ttk.Frame(self, padding=(12, 0, 12, 12))
        content.pack(fill="both", expand=True)

        self.dashboard = DashboardFrame(content)
        self.dashboard.pack(fill="x", pady=(0, 12))

        self.forecast_chart = ForecastChartFrame(content)
        self.forecast_chart.pack(fill="both", expand=True)

    def load_weather(self):
        city = self.city_var.get().strip()
        if not city:
            return messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập tên thành phố.")

        self._set_controls_state("disabled")
        self.status_var.set("Đang chạy API gốc...")
        self.update_idletasks()
        threading.Thread(target=self._api_worker, args=(city,), daemon=True).start()

    def _api_worker(self, city: str) -> None:
        try:
            result = run_original_api(city)
            self.after(0, lambda: self._on_api_result(result, None))
        except Exception as exc:
            self.after(0, lambda: self._on_api_result(None, exc))

    def _on_api_result(self, result, exc) -> None:
        self._set_controls_state("normal")
        if exc:
            self.status_var.set("Có lỗi khi lấy dữ liệu")
            return messagebox.showerror("Lỗi", f"Error: load_weather: {exc}")

        df = getattr(result, "dataframe", None)
        if df is None:
            return self.status_var.set("Dữ liệu trả về không hợp lệ")

        self.dashboard.update_dashboard(df)
        self.forecast_chart.update_forecast_and_chart(df)
        self.status_var.set("Đã cập nhật dashboard và biểu đồ")

    def _set_controls_state(self, state: str) -> None:
        for btn in (self.get_button, self.reset_button, self.help_button, self.today_button):
            btn.config(state=state)

    def show_today_cities(self):
        self._set_controls_state("disabled")
        self.status_var.set("Lấy danh sách thời tiết hôm nay...")
        self.update_idletasks()
        threading.Thread(target=self._today_cities_worker, daemon=True).start()

    def _today_cities_worker(self):
        try:
            df = fetch_today_cities_vn(VN_CITIES)
            self.after(0, lambda: self._show_today_cities(df))
        except Exception as exc:
            self.after(0, lambda: self._today_cities_error(exc))

    def _today_cities_error(self, exc):
        self.status_var.set("Lấy danh sách thất bại")
        self._set_controls_state("normal")
        messagebox.showerror("Lỗi", f"Không thể lấy danh sách hôm nay: {exc}")

    def _show_today_cities(self, df):
        self._set_controls_state("normal")
        win = tk.Toplevel(self)
        win.title("Danh sách thời tiết - Hôm nay")
        win.geometry("700x400")

        tree = ttk.Treeview(win, columns=("city", "temp", "humidity", "wind", "desc"), show="headings")
        for name, label, width, anchor in [
            ("city", "Thành phố", 140, "center"),
            ("temp", "Nhiệt độ (°C)", 100, "center"),
            ("humidity", "Độ ẩm (%)", 100, "center"),
            ("wind", "Mức gió (m/s)", 100, "center"),
            ("desc", "Mô tả", 240, "w"),
        ]:
            tree.heading(name, text=label)
            tree.column(name, width=width, anchor=anchor)
        tree.pack(fill="both", expand=True, padx=8, pady=8)
        for row in df.itertuples(index=False, name=None):
            tree.insert("", tk.END, values=row)
        self.status_var.set("Đã lấy xong danh sách hôm nay")

    def show_help_form(self):
        """Hiển thị form hướng dẫn sử dụng ứng dụng."""
        help_win = tk.Toplevel(self)
        help_win.title("Hướng dẫn sử dụng")
        help_win.geometry("520x360")
        help_win.resizable(False, False)

        frame = ttk.Frame(help_win, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Hướng dẫn sử dụng Weather Dashboard", font=("Arial", 14, "bold")).pack(anchor="w", pady=(0, 12))

        instructions = (
            "1. Nhập tên thành phố vào ô Thành phố.\n"
            "2. Nhấn nút 'Lấy dữ liệu API' để tải dữ liệu thời tiết.\n"
            "3. Ứng dụng sẽ hiển thị dashboard và biểu đồ dự báo.\n"
            "4. Nhấn 'Dùng lại' để xóa dữ liệu đã nhập và reset giao diện.\n"
            "5. Nhấn 'Danh sách thời tiết - hôm nay' để xem nhiều thành phố Việt Nam.\n"
            "\nLưu ý: hãy kiểm tra kết nối Internet và API key nếu có lỗi khi lấy dữ liệu."
        )

        text_widget = tk.Text(frame, wrap="word", height=10, width=60, padx=8, pady=8)
        text_widget.insert("1.0", instructions)
        text_widget.config(state="disabled", bg=self.cget("bg"), relief="flat")
        text_widget.pack(fill="both", expand=True)

        ttk.Button(frame, text="Đóng", command=help_win.destroy).pack(pady=(12, 0))

    def reset_app(self):
        self.city_var.set("")
        self.status_var.set("Nhập thành phố rồi bấm Lấy dữ liệu API")
        self.dashboard.reset()
        self.forecast_chart.clear()

if __name__ == "__main__":
    app = WeatherApp()
    app.mainloop()

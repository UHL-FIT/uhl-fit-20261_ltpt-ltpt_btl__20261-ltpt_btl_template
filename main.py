"""
Bài hoàn chỉnh: Dashboard + Forecast + Biểu đồ
Yêu cầu chính:
- Giữ nguyên file API writeExcel.py.
- Tích hợp từng phần Người 2 và Người 3 vào cùng một bài.
- Biểu đồ bắt đầu từ Điểm 1.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from api_runner import run_original_api
from nguoi2_dashboard import DashboardFrame
from nguoi3_forecast_chart import ForecastChartFrame


class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Weather Dashboard - Tích hợp từng phần")
        self.geometry("1050x760")
        self.minsize(950, 650)

        self.city_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Nhập thành phố rồi bấm Lấy dữ liệu API")

        self._build_header()
        self._build_content()

    def _build_header(self):
        header = ttk.Frame(self, padding=12)
        header.pack(fill="x")

        ttk.Label(header, text="Weather Dashboard", font=("Arial", 20, "bold")).pack(anchor="w")

        input_row = ttk.Frame(header)
        input_row.pack(fill="x", pady=(12, 0))

        ttk.Label(input_row, text="Thành phố:").pack(side="left")
        city_entry = ttk.Entry(input_row, textvariable=self.city_var, width=30)
        city_entry.pack(side="left", padx=8)
        city_entry.bind("<Return>", lambda event: self.load_weather())

        ttk.Button(
    input_row,
    text="Lấy dữ liệu API",command=self.load_weather).pack(side="left")

        ttk.Button(input_row,text="Dùng lại",command=self.reset_app).pack(side="left", padx=8)
        ttk.Label(input_row, textvariable=self.status_var).pack(side="left", padx=12)

    def _build_content(self):
        content = ttk.Frame(self, padding=(12, 0, 12, 12))
        content.pack(fill="both", expand=True)

        self.dashboard = DashboardFrame(content)
        self.dashboard.pack(fill="x", pady=(0, 12))

        self.forecast_chart = ForecastChartFrame(content)
        self.forecast_chart.pack(fill="both", expand=True)

    def load_weather(self):
        city = self.city_var.get().strip()
        self.status_var.set("Đang chạy API gốc...")
        self.update_idletasks()

        try:
            result = run_original_api(city)

            df = result.dataframe
            print(df)
            self.dashboard.update_dashboard(df)
            self.forecast_chart.update_forecast_and_chart(df)
            self.status_var.set("Đã cập nhật dashboard và biểu đồ")
        except Exception as exc:
            self.status_var.set("Có lỗi khi lấy dữ liệu")
            messagebox.showerror("Lỗi", f"Error: load_weather: {str(exc)}")
    def reset_app(self):
        # Xóa ô nhập
        self.city_var.set("")

        # Reset trạng thái
        self.status_var.set("Nhập thành phố rồi bấm Lấy dữ liệu API")

        # Reset dashboard
        self.dashboard.city_value.set("Thành phố: --")
        self.dashboard.temp_value.set("-- °C")
        self.dashboard.humidity_value.set("-- %")
        self.dashboard.wind_value.set("-- m/s")

        # Xóa bảng forecast
        for row_id in self.forecast_chart.table.get_children():
            self.forecast_chart.table.delete(row_id)

        # Xóa biểu đồ
        self.forecast_chart.figure.clear()
        self.forecast_chart.canvas.draw()

if __name__ == "__main__":
    app = WeatherApp()
    app.mainloop()

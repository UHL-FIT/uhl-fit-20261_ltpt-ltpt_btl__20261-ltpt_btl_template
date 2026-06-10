"""
Người 3 - Forecast + biểu đồ kết hợp
- Hiển thị forecast 5 điểm
- Đọc dữ liệu CSV do file API gốc tạo ra
- Vẽ biểu đồ kết hợp:
  + Độ ẩm: biểu đồ cột
  + Nhiệt độ: biểu đồ đường
  + Sức gió: biểu đồ đường nét đứt
- Trục X bắt đầu từ Điểm 1
- Chú thích biểu đồ đặt bên ngoài bên phải
- Khi rê chuột vào từng cột/điểm trên biểu đồ sẽ hiện giá trị chi tiết
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ForecastChartFrame(ttk.LabelFrame):
    def __init__(self, master):
        super().__init__(master, text="Người 3 - Forecast + biểu đồ", padding=12)

        self.table = ttk.Treeview(self, columns=("city", "date", "temp", "humidity", "wind", "description"), show="headings", height=6)
        for name, label, width in [
            ("city", "Thành phố", 70),
            ("date", "Ngày", 150),
            ("temp", "Nhiệt độ", 90),
            ("humidity", "Độ ẩm", 90),
            ("wind", "Sức gió", 90),
            ("description", "Mô tả", 170),
        ]:
            self.table.heading(name, text=label)
            self.table.column(name, width=width, anchor="center")
        self.table.pack(fill="x", pady=(0, 12))

        self.figure = Figure(figsize=(9.2, 4.4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self._hover_connection_id = None
        self._tooltip = None

    def _clear_tooltip(self) -> None:
        """Xóa tooltip hiện tại nếu đang hiển thị trên biểu đồ."""
        if self._tooltip is not None:
            self._tooltip.remove()
            self._tooltip = None
            self.canvas.draw_idle()

    def _show_tooltip(self, ax, x_value: float, y_value: float, text: str) -> None:
        """Hiển thị tooltip nhỏ trên biểu đồ khi rê chuột vào phần dữ liệu."""
        if self._tooltip is not None:
            self._tooltip.remove()

        self._tooltip = ax.annotate(
            text,
            xy=(x_value, y_value),
            xytext=(14, 14),
            textcoords="offset points",
            fontsize=9,
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="gray", alpha=0.95),
            arrowprops=dict(arrowstyle="->", color="gray"),
        )
        self.canvas.draw_idle()

    def update_forecast_and_chart(self, df) -> None:
        chart_df = df.head(5).reset_index(drop=True)
        self.clear_table()
        if chart_df.empty:
            return self.clear_chart()

        for row in chart_df.itertuples(index=False, name=None):
            self.table.insert(
                "",
                tk.END,
                values=(row[0], row[1], f"{row[2]} °C", f"{row[3]} %", f"{row[4]} m/s", row[5]),
            )

        x = np.arange(1, len(chart_df) + 1)
        self.figure.clear()
        ax1 = self.figure.add_subplot(111)
        bars = ax1.bar(x, chart_df["Độ ẩm (%)"], width=0.52, alpha=0.72, label="Độ ẩm (%)")
        ax1.set(title="Biểu đồ thời tiết - rê chuột để xem giá trị", xlabel="Các điểm forecast", ylabel="Độ ẩm (%)")
        ax1.set_xticks(x)
        ax1.set_xticklabels([f"Điểm {i}" for i in x])
        ax1.set_xlim(0.5, len(chart_df) + 0.5)
        ax1.grid(axis="y", linestyle="--", alpha=0.35)

        ax2 = ax1.twinx()
        temp_line, = ax2.plot(x, chart_df["Nhiệt độ (°C)"], marker="o", linewidth=2.2, markersize=7, label="Nhiệt độ (°C)", picker=6)
        wind_line, = ax2.plot(x, chart_df["Mức gió (m/s)"], marker="s", linestyle="--", linewidth=2.2, markersize=7, label="Sức gió (m/s)", picker=6)
        ax2.set_ylabel("Nhiệt độ / Sức gió")

        ax1.legend([bars, temp_line, wind_line], ["Độ ẩm (%)", "Nhiệt độ (°C)", "Sức gió (m/s)"], loc="center left", bbox_to_anchor=(1.08, 0.5))
        self.figure.subplots_adjust(left=0.08, right=0.74, top=0.88, bottom=0.15)

        if self._hover_connection_id is not None:
            self.canvas.mpl_disconnect(self._hover_connection_id)
        self._hover_connection_id = self.canvas.mpl_connect("motion_notify_event", lambda event: self._on_hover(event, chart_df, x, bars, temp_line, wind_line, ax1, ax2))
        self.canvas.draw()

    def _on_hover(self, event, chart_df, x, bars, temp_line, wind_line, ax1, ax2):
        if event.inaxes not in (ax1, ax2):
            self._clear_tooltip()
            return

        def show(idx, title, value, unit, axis, y_pos=None):
            row = chart_df.iloc[idx]
            city = row.get("Thành phố", "")
            day = row.get("Ngày", "")
            y = y_pos if y_pos is not None else value
            self._show_tooltip(axis, x[idx], y, f"Thành phố: {city}\nNgày: {day}\n{title}: {value}{unit}")

        for idx, bar in enumerate(bars):
            if bar.contains(event)[0]:
                return show(idx, "Độ ẩm", bar.get_height(), " %", ax1, bar.get_height())

        for line, title, unit in ((temp_line, "Nhiệt độ", " °C"), (wind_line, "Sức gió", " m/s")):
            contains, info = line.contains(event)
            if contains and info.get("ind"):
                idx = int(info["ind"][0])
                if title == "Nhiệt độ":
                    value = chart_df.iloc[idx].get("Nhiệt độ (°C)")
                else:
                    value = chart_df.iloc[idx].get("Mức gió (m/s)")
                return show(idx, title, value, unit, ax2, value)

        self._clear_tooltip()

    def clear_table(self) -> None:
        """Xóa tất cả hàng hiện có trong bảng forecast."""
        for row_id in self.table.get_children():
            self.table.delete(row_id)

    def clear_chart(self) -> None:
        """Xóa biểu đồ hiện tại và vẽ lại vùng chứa trống."""
        self.figure.clear()
        self.canvas.draw()

    def clear(self) -> None:
        """Xóa cả bảng và biểu đồ khi cần reset giao diện."""
        self.clear_table()
        self.clear_chart()
        self._clear_tooltip()

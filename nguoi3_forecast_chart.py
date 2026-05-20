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
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ForecastChartFrame(ttk.LabelFrame):
    def __init__(self, master):
        super().__init__(master, text="Người 3 - Forecast + biểu đồ", padding=12)

        self.table = ttk.Treeview(
            self,
            columns=("point", "time", "temp", "humidity", "wind", "desc"),
            show="headings",
            height=6,
        )
        self.table.heading("point", text="Thành Phố")
        self.table.heading("time", text="Ngày giờ")
        self.table.heading("temp", text="Nhiệt độ")
        self.table.heading("humidity", text="Độ ẩm")
        self.table.heading("wind", text="Sức gió")
        self.table.heading("desc", text="Mô tả")

        self.table.column("point", width=70, anchor="center")
        self.table.column("time", width=150, anchor="center")
        self.table.column("temp", width=90, anchor="center")
        self.table.column("humidity", width=90, anchor="center")
        self.table.column("wind", width=90, anchor="center")
        self.table.column("desc", width=170, anchor="center")
        self.table.pack(fill="x", pady=(0, 12))

        self.figure, self.ax_humidity = plt.subplots(figsize=(9.2, 4.4))
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self._hover_connection_id = None
        self._tooltip = None

    def _clear_tooltip(self):
        if self._tooltip is not None:
            self._tooltip.remove()
            self._tooltip = None
            self.canvas.draw_idle()

    def _show_tooltip(self, ax, x_value, y_value, text):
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

    def update_forecast_and_chart(self, df):
        # Giữ API gốc không đổi. API gốc tạo 6 dòng, phần biểu đồ lấy 5 điểm đầu tiên.
        chart_df = df.head(5).copy().reset_index(drop=True)

        for row_id in self.table.get_children():
            self.table.delete(row_id)

        for i, row in chart_df.iterrows():
            self.table.insert(
                "",
                tk.END,
                values=(
                    row["Thành phố"],
                    row["Ngày"],
                    f'{row["Nhiệt độ (°C)"]} °C',
                    f'{row["Độ ẩm (%)"]} %',
                    f'{row["Mức gió (m/s)"]} m/s',
                    row["Mô tả"],
                ),
            )

        x = np.arange(1, len(chart_df) + 1)
        city_name = chart_df.iloc[0]["Thành phố"]
        x_labels = chart_df["Ngày"].tolist()

        # Xóa hình cũ để tránh chồng trục khi bấm lấy dữ liệu nhiều lần.
        self.figure.clear()
        ax1 = self.figure.add_subplot(111)

        # Trục trái: Độ ẩm dạng cột.
        bars = ax1.bar(
            x,
            chart_df["Độ ẩm (%)"],
            width=0.52,
            alpha=0.72,
            label="Độ ẩm (%)",
        )
        ax1.set_title("Biểu đồ thời tiết - rê chuột để xem giá trị", fontsize=13, fontweight="bold")
        ax1.set_xlabel("Các điểm forecast")
        ax1.set_ylabel("Độ ẩm (%)")
        ax1.set_xticks(x)
        ax1.set_xticklabels(x_labels)
        ax1.set_xlim(0.5, len(chart_df) + 0.5)
        ax1.grid(axis="y", linestyle="--", alpha=0.35)

        # Trục phải: Nhiệt độ và Sức gió dạng đường.
        ax2 = ax1.twinx()
        temp_line, = ax2.plot(
            x,
            chart_df["Nhiệt độ (°C)"],
            marker="o",
            linewidth=2.2,
            markersize=7,
            label="Nhiệt độ (°C)",
            picker=6,
        )
        wind_line, = ax2.plot(
            x,
            chart_df["Mức gió (m/s)"],
            marker="s",
            linestyle="--",
            linewidth=2.2,
            markersize=7,
            label="Sức gió (m/s)",
            picker=6,
        )
        ax2.set_ylabel("Nhiệt độ / Sức gió")

        # Chú thích nằm bên ngoài biểu đồ, phía bên phải.
        handles = [bars, temp_line, wind_line]
        labels = ["Độ ẩm (%)", "Nhiệt độ (°C)", "Sức gió (m/s)"]
        ax1.legend(
            handles,
            labels,
            loc="center left",
            bbox_to_anchor=(1.08, 0.5),
            borderaxespad=0,
            frameon=True,
        )

        # Chừa khoảng trống bên phải cho chú thích bên ngoài.
        self.figure.subplots_adjust(left=0.08, right=0.74, top=0.88, bottom=0.15)

        # Ngắt sự kiện hover cũ nếu đã vẽ biểu đồ trước đó.
        if self._hover_connection_id is not None:
            self.canvas.mpl_disconnect(self._hover_connection_id)
            self._hover_connection_id = None

        def on_hover(event):
            if event.inaxes not in (ax1, ax2):
                self._clear_tooltip()
                return

            # Hover vào cột độ ẩm.
            for idx, bar in enumerate(bars):
                contains, _ = bar.contains(event)
                if contains:
                    row = chart_df.iloc[idx]
                    point = idx + 1
                    text = (
                        f"Thành phố: {row['Thành phố']}\n"
                        f"Ngày giờ: {row['Ngày Giờ']}\n"
                        f"Độ ẩm: {row['Độ ẩm (%)']} %"
                    )
                    self._show_tooltip(
                        ax1,
                        bar.get_x() + bar.get_width() / 2,
                        bar.get_height(),
                        text,
                    )
                    return

            # Hover vào điểm nhiệt độ.
            contains_temp, info_temp = temp_line.contains(event)
            if contains_temp and len(info_temp.get("ind", [])) > 0:
                idx = int(info_temp["ind"][0])
                row = chart_df.iloc[idx]
                point = idx + 1
                text = (
                    f"Thành phố: {row['Thành phố']}\n"
                    f"Ngày giờ: {row['Ngày Giờ']}\n"
                    f"Nhiệt độ: {row['Nhiệt độ (°C)']} °C"
                )
                self._show_tooltip(ax2, x[idx], row["Nhiệt độ (°C)"], text)
                return

            # Hover vào điểm sức gió.
            contains_wind, info_wind = wind_line.contains(event)
            if contains_wind and len(info_wind.get("ind", [])) > 0:
                idx = int(info_wind["ind"][0])
                row = chart_df.iloc[idx]
                point = idx + 1
                text = (
                    f"Thành phố: {row['Thành phố']}\n"
                    f"Ngày giờ: {row['Ngày Giờ']}\n"
                    f"Sức gió: {row['Mức gió (m/s)']} m/s"
                )
                self._show_tooltip(ax2, x[idx], row["Mức gió (m/s)"], text)
                return

            self._clear_tooltip()

        self._hover_connection_id = self.canvas.mpl_connect("motion_notify_event", on_hover)
        self.canvas.draw()

"""
Người 2 - Giao diện dashboard
- Hiển thị nhiệt độ
- Hiển thị độ ẩm
- Hiển thị sức gió
- Ô nhập thành phố nằm ở main.py
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import pandas as pd


class DashboardFrame(ttk.LabelFrame):
    def __init__(self, master):
        super().__init__(master, text="Người 2 - Giao diện dashboard", padding=12)

        self.city_value, self.temp_value, self.humidity_value, self.wind_value = [
            tk.StringVar(value=v) for v in ("Thành phố: --", "-- °C", "-- %", "-- m/s")
        ]

        ttk.Label(self, textvariable=self.city_value, font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 10))

        cards = ttk.Frame(self)
        cards.pack(fill="x")
        for idx, (title, var) in enumerate([
            ("🌡️ Nhiệt độ", self.temp_value),
            ("💧 Độ ẩm", self.humidity_value),
            ("🌬️ Sức gió", self.wind_value),
        ]):
            self._create_card(cards, title, var, idx)

    def _create_card(self, parent: ttk.Frame, title: str, variable: tk.StringVar, column: int) -> None:
        """Tạo một thẻ hiển thị thông tin nhỏ như nhiệt độ, độ ẩm hoặc gió."""
        frame = ttk.Frame(parent, padding=12, relief="ridge")
        frame.grid(row=0, column=column, sticky="nsew", padx=6)
        parent.columnconfigure(column, weight=1)

        ttk.Label(frame, text=title, font=("Arial", 11, "bold")).pack(anchor="w")
        ttk.Label(frame, textvariable=variable, font=("Arial", 18, "bold")).pack(anchor="w", pady=(8, 0))

    def update_dashboard(self, df: "pd.DataFrame") -> None:
        """Cập nhật dữ liệu dashboard từ dòng dữ liệu đầu tiên của DataFrame."""
        first_row = df.iloc[0]
        self.city_value.set(f"Thành phố: {first_row['Thành phố']}")
        self.temp_value.set(f"{first_row['Nhiệt độ (°C)']} °C")
        self.humidity_value.set(f"{first_row['Độ ẩm (%)']} %")
        self.wind_value.set(f"{first_row['Mức gió (m/s)']} m/s")

    def reset(self) -> None:
        """Đặt lại các giá trị dashboard về trạng thái mặc định."""
        self.city_value.set("Thành phố: --")
        self.temp_value.set("-- °C")
        self.humidity_value.set("-- %")
        self.wind_value.set("-- m/s")

"""
Người 2 - Giao diện dashboard
- Hiển thị nhiệt độ
- Hiển thị độ ẩm
- Hiển thị sức gió
- Ô nhập thành phố nằm ở main.py
- Đã loại bỏ danh sách thành phố đã nhập theo yêu cầu
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class DashboardFrame(ttk.LabelFrame):
    def __init__(self, master):
        super().__init__(master, text="Người 2 - Giao diện dashboard", padding=12)

        self.temp_value = tk.StringVar(value="-- °C")
        self.humidity_value = tk.StringVar(value="-- %")
        self.wind_value = tk.StringVar(value="-- m/s")
        self.city_value = tk.StringVar(value="Thành phố: --")

        ttk.Label(self, textvariable=self.city_value, font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 10))

        cards = ttk.Frame(self)
        cards.pack(fill="x")

        self._create_card(cards, "🌡️ Nhiệt độ", self.temp_value, 0)
        self._create_card(cards, "💧 Độ ẩm", self.humidity_value, 1)
        self._create_card(cards, "🌬️ Sức gió", self.wind_value, 2)

    def _create_card(self, parent, title: str, variable: tk.StringVar, column: int):
        frame = ttk.Frame(parent, padding=12, relief="ridge")
        frame.grid(row=0, column=column, sticky="nsew", padx=6)
        parent.columnconfigure(column, weight=1)

        ttk.Label(frame, text=title, font=("Arial", 11, "bold")).pack(anchor="w")
        ttk.Label(frame, textvariable=variable, font=("Arial", 18, "bold")).pack(anchor="w", pady=(8, 0))

    def update_dashboard(self, df):
        first = df.iloc[0]
        city = str(first["Thành phố"])

        self.city_value.set(f"Thành phố: {city}")

        self.temp_value.set(f'{first["Nhiệt độ (°C)"]} °C')
        self.humidity_value.set(f'{first["Độ ẩm (%)"]} %')
        self.wind_value.set(f'{first["Mức gió (m/s)"]} m/s')

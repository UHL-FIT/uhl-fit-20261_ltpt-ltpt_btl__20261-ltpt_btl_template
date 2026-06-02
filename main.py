"""
Bài hoàn chỉnh: Dashboard + Forecast + Biểu đồ
Kiến trúc MVC:
  - Model  : CSV (đọc/ghi bằng Pandas + Numpy)
  - View   : Tkinter (Main window + Sub window Thêm + Sub window Sửa)
  - Controller: Python (WeatherApp, AddWindow, EditWindow)
Bổ sung đủ tiêu chí 8 điểm:
  - Thêm / Sửa / Xóa dữ liệu trong bảng
  - Import CSV / Export CSV
  - About window (phiên bản, tác giả, ngày phát hành)
  - Tìm kiếm dữ liệu
  - Thống kê (numpy + pandas): nhiệt độ TB, max, min, độ ẩm TB, gió TB
  - Input validation + messagebox đầy đủ
  - Sub window Thêm, Sub window Sửa
  - Xóa có xác nhận, sửa nhiều dòng báo lỗi
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import date

import numpy as np
import pandas as pd

from api_runner import fetch_today_cities_vn, run_original_api
from nguoi2_dashboard import DashboardFrame
from nguoi3_forecast_chart import ForecastChartFrame

# ───────────────────────── Hằng số ─────────────────────────────
APP_NAME    = "Weather Dashboard"
APP_VERSION = "1.0.0"
APP_AUTHOR  = "Nhóm 99"
APP_DATE    = "02/06/2025"

COLUMNS = ["Thành phố", "Ngày", "Nhiệt độ (°C)", "Độ ẩm (%)", "Mức gió (m/s)", "Mô tả"]

VN_CITIES = [
    "Hanoi", "Ho Chi Minh", "Da Nang", "Hai Phong", "Can Tho",
    "Nha Trang", "Hue", "Vung Tau", "Bien Hoa", "Buon Ma Thuot",
    "Rach Gia", "Phan Thiet", "Quang Ninh",
]


# ═══════════════════════ Sub window: THÊM ═══════════════════════
class AddWindow(tk.Toplevel):
    """Sub window để thêm một bản ghi thời tiết mới vào bảng."""

    def __init__(self, master: "WeatherApp"):
        super().__init__(master)
        self.master_app = master
        self.title("➕ Thêm dữ liệu thời tiết")
        self.geometry("420x360")
        self.resizable(False, False)
        self.grab_set()  # Modal

        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Thêm dữ liệu thời tiết",
                  font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 12))

        self._vars: dict[str, tk.StringVar] = {}
        fields = [
            ("Thành phố",      "city",  "Ví dụ: Hanoi"),
            ("Ngày",           "date",  "Ví dụ: 2025-06-02"),
            ("Nhiệt độ (°C)",  "temp",  "Ví dụ: 30.5"),
            ("Độ ẩm (%)",      "humid", "Ví dụ: 75"),
            ("Mức gió (m/s)",  "wind",  "Ví dụ: 3.2"),
            ("Mô tả",          "desc",  "Ví dụ: Mưa nhẹ"),
        ]

        form = ttk.Frame(frame)
        form.pack(fill="x")
        for i, (label, key, placeholder) in enumerate(fields):
            ttk.Label(form, text=f"{label}:", width=16, anchor="w").grid(
                row=i, column=0, sticky="w", pady=5)
            var = tk.StringVar()
            entry = ttk.Entry(form, textvariable=var, width=28)
            entry.grid(row=i, column=1, sticky="w", pady=5)
            entry.insert(0, placeholder)
            entry.bind("<FocusIn>",  lambda e, p=placeholder, v=var: v.set("") if v.get() == p else None)
            self._vars[key] = var

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=(16, 0))
        ttk.Button(btn_frame, text="✅ Lưu",  command=self._save).pack(side="left", padx=8)
        ttk.Button(btn_frame, text="❌ Hủy",  command=self.destroy).pack(side="left", padx=8)

    def _save(self):
        city  = self._vars["city"].get().strip()
        day   = self._vars["date"].get().strip()
        temp  = self._vars["temp"].get().strip()
        humid = self._vars["humid"].get().strip()
        wind  = self._vars["wind"].get().strip()
        desc  = self._vars["desc"].get().strip()

        # ── Validation ──
        placeholders = {"Ví dụ: Hanoi", "Ví dụ: 2025-06-02", "Ví dụ: 30.5",
                        "Ví dụ: 75", "Ví dụ: 3.2", "Ví dụ: Mưa nhẹ"}
        for name, val in [("Thành phố", city), ("Ngày", day), ("Nhiệt độ", temp),
                           ("Độ ẩm", humid), ("Mức gió", wind), ("Mô tả", desc)]:
            if not val or val in placeholders:
                return messagebox.showwarning("Thiếu dữ liệu",
                    f"⚠️ Vui lòng nhập đầy đủ trường: {name}", parent=self)

        try:
            float(temp)
        except ValueError:
            return messagebox.showwarning("Sai kiểu dữ liệu",
                "⚠️ Nhiệt độ phải là số.\nVí dụ: 30.5", parent=self)
        try:
            float(humid)
        except ValueError:
            return messagebox.showwarning("Sai kiểu dữ liệu",
                "⚠️ Độ ẩm phải là số.\nVí dụ: 75", parent=self)
        try:
            float(wind)
        except ValueError:
            return messagebox.showwarning("Sai kiểu dữ liệu",
                "⚠️ Mức gió phải là số.\nVí dụ: 3.2", parent=self)

        new_row = pd.DataFrame([{
            "Thành phố":     city,
            "Ngày":          day,
            "Nhiệt độ (°C)": float(temp),
            "Độ ẩm (%)":     float(humid),
            "Mức gió (m/s)": float(wind),
            "Mô tả":         desc,
        }])

        if self.master_app._current_df is None:
            self.master_app._current_df = new_row
        else:
            self.master_app._current_df = pd.concat(
                [self.master_app._current_df, new_row], ignore_index=True)

        self.master_app._refresh_table()
        self.master_app._update_stats(self.master_app._current_df)
        self.master_app.status_var.set("✅ Đã thêm bản ghi mới")
        messagebox.showinfo("Thành công", "✅ Đã thêm dữ liệu vào bảng!", parent=self)
        self.destroy()


# ═══════════════════════ Sub window: SỬA ════════════════════════
class EditWindow(tk.Toplevel):
    """Sub window để sửa một bản ghi đang được chọn trong bảng."""

    def __init__(self, master: "WeatherApp", row_index: int, row_data: dict):
        super().__init__(master)
        self.master_app = master
        self.row_index  = row_index
        self.title("✏️ Sửa dữ liệu thời tiết")
        self.geometry("420x360")
        self.resizable(False, False)
        self.grab_set()

        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Sửa dữ liệu thời tiết",
                  font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 12))

        self._vars: dict[str, tk.StringVar] = {}
        fields = [
            ("Thành phố",      "Thành phố"),
            ("Ngày",           "Ngày"),
            ("Nhiệt độ (°C)",  "Nhiệt độ (°C)"),
            ("Độ ẩm (%)",      "Độ ẩm (%)"),
            ("Mức gió (m/s)",  "Mức gió (m/s)"),
            ("Mô tả",          "Mô tả"),
        ]

        form = ttk.Frame(frame)
        form.pack(fill="x")
        for i, (label, col_key) in enumerate(fields):
            ttk.Label(form, text=f"{label}:", width=16, anchor="w").grid(
                row=i, column=0, sticky="w", pady=5)
            var = tk.StringVar(value=str(row_data.get(col_key, "")))
            ttk.Entry(form, textvariable=var, width=28).grid(
                row=i, column=1, sticky="w", pady=5)
            self._vars[col_key] = var

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=(16, 0))
        ttk.Button(btn_frame, text="✅ Lưu",  command=self._save).pack(side="left", padx=8)
        ttk.Button(btn_frame, text="❌ Hủy",  command=self.destroy).pack(side="left", padx=8)

    def _save(self):
        city  = self._vars["Thành phố"].get().strip()
        day   = self._vars["Ngày"].get().strip()
        temp  = self._vars["Nhiệt độ (°C)"].get().strip()
        humid = self._vars["Độ ẩm (%)"].get().strip()
        wind  = self._vars["Mức gió (m/s)"].get().strip()
        desc  = self._vars["Mô tả"].get().strip()

        # ── Validation ──
        for name, val in [("Thành phố", city), ("Ngày", day), ("Mô tả", desc)]:
            if not val:
                return messagebox.showwarning("Thiếu dữ liệu",
                    f"⚠️ Vui lòng nhập đầy đủ trường: {name}", parent=self)
        try:
            float(temp)
        except ValueError:
            return messagebox.showwarning("Sai kiểu dữ liệu",
                "⚠️ Nhiệt độ phải là số.\nVí dụ: 30.5", parent=self)
        try:
            float(humid)
        except ValueError:
            return messagebox.showwarning("Sai kiểu dữ liệu",
                "⚠️ Độ ẩm phải là số.\nVí dụ: 75", parent=self)
        try:
            float(wind)
        except ValueError:
            return messagebox.showwarning("Sai kiểu dữ liệu",
                "⚠️ Mức gió phải là số.\nVí dụ: 3.2", parent=self)

        df = self.master_app._current_df
        df.at[self.row_index, "Thành phố"]     = city
        df.at[self.row_index, "Ngày"]           = day
        df.at[self.row_index, "Nhiệt độ (°C)"]  = float(temp)
        df.at[self.row_index, "Độ ẩm (%)"]      = float(humid)
        df.at[self.row_index, "Mức gió (m/s)"]  = float(wind)
        df.at[self.row_index, "Mô tả"]          = desc

        self.master_app._refresh_table()
        self.master_app._update_stats(df)
        self.master_app.status_var.set("✅ Đã cập nhật bản ghi")
        messagebox.showinfo("Thành công", "✅ Đã lưu thay đổi!", parent=self)
        self.destroy()


# ═══════════════════════ Main Window ════════════════════════════
class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1150x820")
        self.minsize(950, 700)

        self._current_df: pd.DataFrame | None = None

        self.city_var   = tk.StringVar(value="")
        self.search_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Nhập thành phố rồi bấm Lấy dữ liệu API")

        self._build_menubar()
        self._build_header()
        self._build_stats_bar()
        self._build_content()

    # ── Menu bar ─────────────────────────────────────────────────
    def _build_menubar(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="📥  Import CSV...", command=self.import_csv)
        file_menu.add_command(label="📤  Export CSV...", command=self.export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="❌  Thoát", command=self.quit)
        menubar.add_cascade(label="File", menu=file_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="📖  Hướng dẫn", command=self.show_help_form)
        help_menu.add_command(label="ℹ️   Giới thiệu", command=self.show_about)
        menubar.add_cascade(label="Trợ giúp", menu=help_menu)

        self.config(menu=menubar)

    # ── Header ───────────────────────────────────────────────────
    def _build_header(self):
        header = ttk.Frame(self, padding=(12, 10, 12, 6))
        header.pack(fill="x")

        ttk.Label(header, text=f"🌤  {APP_NAME}",
                  font=("Arial", 20, "bold")).pack(anchor="w")

        # Hàng 1: nhập thành phố + nút API
        row1 = ttk.Frame(header)
        row1.pack(fill="x", pady=(10, 4))

        ttk.Label(row1, text="Thành phố:").pack(side="left")
        city_entry = ttk.Entry(row1, textvariable=self.city_var, width=26)
        city_entry.pack(side="left", padx=6)
        city_entry.bind("<Return>", lambda e: self.load_weather())

        api_buttons = [
            ("🔍 Lấy dữ liệu", self.load_weather,     "get"),
            ("🌏 Hôm nay",      self.show_today_cities, "tod"),
            ("🔄 Dùng lại",     self.reset_app,         "rst"),
            ("ℹ️  About",        self.show_about,        "abt"),
        ]
        self._btn: dict[str, ttk.Button] = {}
        for label, cmd, key in api_buttons:
            btn = ttk.Button(row1, text=label, command=cmd)
            btn.pack(side="left", padx=4)
            self._btn[key] = btn

        # Hàng 2: CRUD + Import/Export
        row2 = ttk.Frame(header)
        row2.pack(fill="x", pady=(0, 4))

        ttk.Label(row2, text="Dữ liệu bảng:").pack(side="left")
        crud_buttons = [
            ("➕ Thêm",       self.open_add_window,  "add"),
            ("✏️  Sửa",        self.open_edit_window, "edit"),
            ("🗑️  Xóa",        self.delete_row,       "del"),
            ("📥 Import CSV", self.import_csv,        "imp"),
            ("📤 Export CSV", self.export_csv,        "exp"),
        ]
        for label, cmd, key in crud_buttons:
            btn = ttk.Button(row2, text=label, command=cmd)
            btn.pack(side="left", padx=4)
            self._btn[key] = btn

        # Hàng 3: tìm kiếm
        row3 = ttk.Frame(header)
        row3.pack(fill="x", pady=(0, 4))

        ttk.Label(row3, text="🔎 Tìm kiếm:").pack(side="left")
        search_entry = ttk.Entry(row3, textvariable=self.search_var, width=28)
        search_entry.pack(side="left", padx=6)
        search_entry.bind("<KeyRelease>", lambda e: self._filter_table())
        ttk.Button(row3, text="Xóa bộ lọc",
                   command=self._clear_search).pack(side="left", padx=4)
        ttk.Label(row3, textvariable=self.status_var,
                  foreground="gray").pack(side="left", padx=12)

    # ── Thanh thống kê ───────────────────────────────────────────
    def _build_stats_bar(self):
        stats_frame = ttk.LabelFrame(
            self, text="📊 Thống kê dữ liệu (Pandas + Numpy)", padding=(12, 6))
        stats_frame.pack(fill="x", padx=12, pady=(0, 6))

        self._stat_vars: dict[str, tk.StringVar] = {}
        labels = [
            ("avg_temp",  "🌡️ Nhiệt độ TB:"),
            ("max_temp",  "🔺 Cao nhất:"),
            ("min_temp",  "🔻 Thấp nhất:"),
            ("avg_humid", "💧 Độ ẩm TB:"),
            ("avg_wind",  "🌬️ Gió TB:"),
            ("count",     "📅 Số bản ghi:"),
        ]
        for i, (key, text) in enumerate(labels):
            self._stat_vars[key] = tk.StringVar(value="--")
            ttk.Label(stats_frame, text=text, font=("Arial", 9, "bold")).grid(
                row=0, column=i * 2, sticky="w", padx=(8, 2))
            ttk.Label(stats_frame, textvariable=self._stat_vars[key],
                      foreground="#1a6fbf").grid(
                row=0, column=i * 2 + 1, sticky="w", padx=(0, 16))

    # ── Nội dung chính ───────────────────────────────────────────
    def _build_content(self):
        content = ttk.Frame(self, padding=(12, 0, 12, 12))
        content.pack(fill="both", expand=True)

        self.dashboard = DashboardFrame(content)
        self.dashboard.pack(fill="x", pady=(0, 10))

        self.forecast_chart = ForecastChartFrame(content)
        self.forecast_chart.pack(fill="both", expand=True)

    # ── Lấy dữ liệu API ─────────────────────────────────────────
    def load_weather(self):
        city = self.city_var.get().strip()
        if not city:
            return messagebox.showwarning("Thiếu dữ liệu",
                "⚠️ Vui lòng nhập tên thành phố trước khi lấy dữ liệu.")
        if any(ch.isdigit() for ch in city):
            return messagebox.showwarning("Dữ liệu không hợp lệ",
                "⚠️ Tên thành phố không được chứa số.\nVí dụ đúng: Hanoi, Da Nang")
        if len(city) < 2:
            return messagebox.showwarning("Dữ liệu không hợp lệ",
                "⚠️ Tên thành phố quá ngắn. Vui lòng nhập ít nhất 2 ký tự.")

        self._set_controls_state("disabled")
        self.status_var.set("⏳ Đang gọi API...")
        self.update_idletasks()
        threading.Thread(target=self._api_worker, args=(city,), daemon=True).start()

    def _api_worker(self, city: str):
        try:
            result = run_original_api(city)
            self.after(0, lambda: self._on_api_result(result, None))
        except Exception as exc:
            self.after(0, lambda: self._on_api_result(None, exc))

    def _on_api_result(self, result, exc):
        self._set_controls_state("normal")
        if exc:
            self.status_var.set("❌ Có lỗi khi lấy dữ liệu")
            return messagebox.showerror("Lỗi API",
                f"Không thể lấy dữ liệu thời tiết.\n\nChi tiết: {exc}\n\n"
                "Gợi ý: Kiểm tra lại tên thành phố hoặc kết nối Internet.")
        df = getattr(result, "dataframe", None)
        if df is None or df.empty:
            self.status_var.set("⚠️ Dữ liệu trả về không hợp lệ")
            return messagebox.showwarning("Dữ liệu rỗng",
                "API trả về dữ liệu rỗng. Vui lòng thử lại.")

        self._current_df = df.reset_index(drop=True)
        self._update_stats(self._current_df)
        self.dashboard.update_dashboard(self._current_df)
        self.forecast_chart.update_forecast_and_chart(self._current_df)
        self.status_var.set(f"✅ Đã cập nhật — {len(self._current_df)} bản ghi")

    # ── CRUD: Thêm ───────────────────────────────────────────────
    def open_add_window(self):
        AddWindow(self)

    # ── CRUD: Sửa ────────────────────────────────────────────────
    def open_edit_window(self):
        selected = self.forecast_chart.table.selection()
        if not selected:
            return messagebox.showwarning("Chưa chọn dòng",
                "⚠️ Vui lòng chọn 1 dòng trong bảng để sửa.")
        if len(selected) > 1:
            return messagebox.showwarning("Chọn nhiều dòng",
                "⚠️ Chỉ được chọn 1 dòng để sửa.\nVui lòng chọn lại.")
        if self._current_df is None:
            return messagebox.showwarning("Chưa có dữ liệu",
                "⚠️ Chưa có dữ liệu trong bảng.")

        item_id   = selected[0]
        row_index = self.forecast_chart.table.index(item_id)
        row_data  = self._current_df.iloc[row_index].to_dict()
        EditWindow(self, row_index, row_data)

    # ── CRUD: Xóa ────────────────────────────────────────────────
    def delete_row(self):
        selected = self.forecast_chart.table.selection()
        if not selected:
            return messagebox.showwarning("Chưa chọn dòng",
                "⚠️ Vui lòng chọn ít nhất 1 dòng trong bảng để xóa.")
        if self._current_df is None:
            return

        confirm = messagebox.askyesno("Xác nhận xóa",
            f"⚠️ Bạn có chắc muốn xóa {len(selected)} dòng đã chọn không?")
        if not confirm:
            return

        indexes = sorted(
            [self.forecast_chart.table.index(item) for item in selected],
            reverse=True)
        self._current_df = self._current_df.drop(
            index=indexes).reset_index(drop=True)

        self._refresh_table()
        self._update_stats(self._current_df)
        self.status_var.set(f"✅ Đã xóa {len(selected)} dòng")

    # ── Import CSV ───────────────────────────────────────────────
    def import_csv(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Chọn file CSV để import",
        )
        if not file_path:
            return

        try:
            df = pd.read_csv(file_path, encoding="utf-8-sig")
        except Exception as exc:
            return messagebox.showerror("Lỗi đọc file",
                f"Không thể đọc file CSV.\n\nChi tiết: {exc}")

        if df.empty:
            return messagebox.showwarning("File rỗng",
                "⚠️ File CSV không có dữ liệu.")

        missing = [c for c in COLUMNS if c not in df.columns]
        if missing:
            return messagebox.showwarning("Thiếu cột",
                f"⚠️ File CSV thiếu các cột: {', '.join(missing)}\n"
                f"Cần có đủ: {', '.join(COLUMNS)}")

        self._current_df = df[COLUMNS].reset_index(drop=True)
        self._refresh_table()
        self._update_stats(self._current_df)
        self.dashboard.update_dashboard(self._current_df)
        self.status_var.set(f"✅ Đã import {len(self._current_df)} bản ghi từ CSV")
        messagebox.showinfo("Import thành công",
            f"✅ Đã import {len(self._current_df)} bản ghi!")

    # ── Export CSV ───────────────────────────────────────────────
    def export_csv(self):
        if self._current_df is None or self._current_df.empty:
            return messagebox.showwarning("Chưa có dữ liệu",
                "⚠️ Chưa có dữ liệu để xuất.\nVui lòng lấy dữ liệu trước.")

        city = self.city_var.get().strip() or "weather"
        default_name = f"{city}_{date.today().strftime('%Y%m%d')}.csv"
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Lưu file CSV",
        )
        if not file_path:
            return

        try:
            self._current_df.to_csv(file_path, index=False, encoding="utf-8-sig")
            messagebox.showinfo("Export thành công",
                f"✅ Đã xuất dữ liệu ra:\n{file_path}")
            self.status_var.set(f"✅ Đã export: {file_path}")
        except Exception as exc:
            messagebox.showerror("Lỗi xuất file",
                f"Không thể lưu file.\n\nChi tiết: {exc}")

    # ── Thống kê (numpy + pandas) ────────────────────────────────
    def _update_stats(self, df: pd.DataFrame):
        try:
            temps  = pd.to_numeric(df["Nhiệt độ (°C)"],  errors="coerce")
            humids = pd.to_numeric(df["Độ ẩm (%)"],      errors="coerce")
            winds  = pd.to_numeric(df["Mức gió (m/s)"],  errors="coerce")

            self._stat_vars["avg_temp"].set(f"{np.nanmean(temps):.1f} °C")
            self._stat_vars["max_temp"].set(f"{np.nanmax(temps):.1f} °C")
            self._stat_vars["min_temp"].set(f"{np.nanmin(temps):.1f} °C")
            self._stat_vars["avg_humid"].set(f"{np.nanmean(humids):.1f} %")
            self._stat_vars["avg_wind"].set(f"{np.nanmean(winds):.2f} m/s")
            self._stat_vars["count"].set(str(len(df)))
        except Exception:
            for v in self._stat_vars.values():
                v.set("--")

    def _reset_stats(self):
        for v in self._stat_vars.values():
            v.set("--")

    # ── Tìm kiếm ────────────────────────────────────────────────
    def _filter_table(self):
        keyword = self.search_var.get().strip().lower()
        if self._current_df is None:
            return
        if not keyword:
            self._refresh_table()
            return

        mask = (self._current_df.astype(str)
                .apply(lambda col: col.str.lower().str.contains(keyword, na=False))
                .any(axis=1))
        filtered = self._current_df[mask]

        self.forecast_chart.clear_table()
        for row in filtered.itertuples(index=False, name=None):
            self.forecast_chart.table.insert("", tk.END,
                values=(row[0], row[1], f"{row[2]} °C",
                        f"{row[3]} %", f"{row[4]} m/s", row[5]))

        if filtered.empty:
            self.status_var.set(f"🔎 Không tìm thấy: '{keyword}'")
        else:
            self.status_var.set(f"🔎 {len(filtered)} kết quả cho '{keyword}'")

    def _clear_search(self):
        self.search_var.set("")
        if self._current_df is not None:
            self._refresh_table()
        self.status_var.set("✅ Đã xóa bộ lọc tìm kiếm")

    # ── Làm mới bảng từ _current_df ─────────────────────────────
    def _refresh_table(self):
        self.forecast_chart.clear_table()
        if self._current_df is None:
            return
        for row in self._current_df.itertuples(index=False, name=None):
            self.forecast_chart.table.insert("", tk.END,
                values=(row[0], row[1], f"{row[2]} °C",
                        f"{row[3]} %", f"{row[4]} m/s", row[5]))

    # ── Danh sách thời tiết hôm nay ─────────────────────────────
    def show_today_cities(self):
        self._set_controls_state("disabled")
        self.status_var.set("⏳ Đang lấy danh sách thời tiết hôm nay...")
        self.update_idletasks()
        threading.Thread(target=self._today_cities_worker, daemon=True).start()

    def _today_cities_worker(self):
        try:
            df = fetch_today_cities_vn(VN_CITIES)
            self.after(0, lambda: self._show_today_cities_window(df))
        except Exception as exc:
            self.after(0, lambda: (
                self._set_controls_state("normal"),
                messagebox.showerror("Lỗi",
                    f"Không thể lấy danh sách hôm nay:\n{exc}"),
            ))

    def _show_today_cities_window(self, df: pd.DataFrame):
        self._set_controls_state("normal")
        self.status_var.set(f"✅ Đã lấy thời tiết {len(df)} thành phố")

        win = tk.Toplevel(self)
        win.title("🌏 Danh sách thời tiết hôm nay — Việt Nam")
        win.geometry("760x440")

        ttk.Label(win, text="Thời tiết hôm nay — các thành phố Việt Nam",
                  font=("Arial", 13, "bold"), padding=10).pack(anchor="w")

        frame = ttk.Frame(win)
        frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        cols = [("city","Thành phố",140), ("temp","Nhiệt độ (°C)",110),
                ("humidity","Độ ẩm (%)",100), ("wind","Sức gió (m/s)",110),
                ("desc","Mô tả",250)]
        tree = ttk.Treeview(frame, columns=[c[0] for c in cols], show="headings")
        for col_id, label, width in cols:
            tree.heading(col_id, text=label)
            tree.column(col_id, width=width, anchor="center")

        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        for row in df.itertuples(index=False, name=None):
            tree.insert("", tk.END, values=row)

        ttk.Button(win, text="Đóng", command=win.destroy).pack(pady=(0, 8))

    # ── About window ────────────────────────────────────────────
    def show_about(self):
        about = tk.Toplevel(self)
        about.title("ℹ️ Giới thiệu ứng dụng")
        about.geometry("400x310")
        about.resizable(False, False)
        about.grab_set()

        frame = ttk.Frame(about, padding=24)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="🌤 Weather Dashboard",
                  font=("Arial", 16, "bold")).pack(pady=(0, 6))
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=8)

        info = [
            ("Phiên bản",       APP_VERSION),
            ("Tác giả",         APP_AUTHOR),
            ("Ngày phát hành",  APP_DATE),
            ("Nguồn dữ liệu",   "OpenWeatherMap API"),
            ("Thư viện",        "Tkinter · Pandas · Numpy · Matplotlib"),
        ]
        for label, value in info:
            row = ttk.Frame(frame)
            row.pack(fill="x", pady=3)
            ttk.Label(row, text=f"{label}:", width=18, anchor="w",
                      font=("Arial", 10, "bold")).pack(side="left")
            ttk.Label(row, text=value, anchor="w").pack(side="left")

        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=10)
        ttk.Button(frame, text="Đóng", command=about.destroy).pack()

    # ── Hướng dẫn ───────────────────────────────────────────────
    def show_help_form(self):
        win = tk.Toplevel(self)
        win.title("📖 Hướng dẫn sử dụng")
        win.geometry("540x430")
        win.resizable(False, False)

        frame = ttk.Frame(win, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Hướng dẫn sử dụng Weather Dashboard",
                  font=("Arial", 14, "bold")).pack(anchor="w", pady=(0, 10))

        instructions = (
            "📡 LẤY DỮ LIỆU\n"
            "  1. Nhập tên thành phố (ví dụ: Hanoi, Da Nang).\n"
            "  2. Nhấn 'Lấy dữ liệu' hoặc Enter để tải dự báo 5 ngày.\n"
            "  3. Nhấn 'Hôm nay' để xem nhiều thành phố Việt Nam.\n\n"
            "📋 THAO TÁC BẢNG DỮ LIỆU\n"
            "  4. Nhấn 'Thêm' để mở form nhập bản ghi mới.\n"
            "  5. Chọn 1 dòng rồi nhấn 'Sửa' để chỉnh sửa.\n"
            "  6. Chọn 1 hoặc nhiều dòng rồi nhấn 'Xóa'.\n\n"
            "📁 FILE CSV\n"
            "  7. Nhấn 'Import CSV' để tải dữ liệu từ file CSV.\n"
            "  8. Nhấn 'Export CSV' để lưu bảng hiện tại ra file.\n\n"
            "🔎 TÌM KIẾM\n"
            "  9. Gõ từ khóa vào ô Tìm kiếm để lọc bảng realtime.\n\n"
            "⚠️  Cần kết nối Internet và API key hợp lệ khi gọi API."
        )

        text = tk.Text(frame, wrap="word", height=16, padx=8, pady=8)
        text.insert("1.0", instructions)
        text.config(state="disabled", bg=self.cget("bg"), relief="flat")
        text.pack(fill="both", expand=True)
        ttk.Button(frame, text="Đóng", command=win.destroy).pack(pady=(10, 0))

    # ── Reset ────────────────────────────────────────────────────
    def reset_app(self):
        self.city_var.set("")
        self.search_var.set("")
        self._current_df = None
        self.status_var.set("Nhập thành phố rồi bấm Lấy dữ liệu API")
        self._reset_stats()
        self.dashboard.reset()
        self.forecast_chart.clear()

    # ── Tiện ích ─────────────────────────────────────────────────
    def _set_controls_state(self, state: str):
        for btn in self._btn.values():
            btn.config(state=state)


if __name__ == "__main__":
    app = WeatherApp()
    app.mainloop()
"""
File trung gian để tích hợp API gốc vào giao diện.
KHÔNG sửa writeExcel.py.

Cách hoạt động:
1. Nhận tên thành phố từ giao diện.
2. Chạy writeExcel.py bằng subprocess.
3. Đọc file CSV mà writeExcel.py tạo ra: danhsachtt5ngay.csv.
"""

from __future__ import annotations
from dataclasses import dataclass
import os
import subprocess
import sys
from pathlib import Path
import re

import requests

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
API_FILE = BASE_DIR / "writeExcel.py"
CSV_FILE = BASE_DIR / "danhsachtt5ngay.csv"
WEATHER_TRANSLATIONS = {
    "clear sky": "Trời quang",
    "few clouds": "Ít mây",
    "scattered clouds": "Mây rải rác",
    "broken clouds": "Nhiều mây",
    "overcast clouds": "Trời nhiều mây",
    "light rain": "Mưa nhẹ",
    "moderate rain": "Mưa vừa",
    "heavy intensity rain": "Mưa lớn",
}


@dataclass
class ApiResult:
    dataframe: pd.DataFrame
    message: str


def _build_subprocess_env() -> dict[str, str]:
    """Tạo môi trường cho subprocess.

    Môi trường này dùng UTF-8 để hỗ trợ tên thành phố có dấu và emoji.
    """
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def _run_api_script(city: str) -> subprocess.CompletedProcess[str]:
    """Chạy file writeExcel.py bằng lệnh Python riêng.

    Hàm này trả về đối tượng CompletedProcess chứa stdout, stderr và mã thoát.
    """
    return subprocess.run(
        [sys.executable, str(API_FILE), city],
        capture_output=True,
        text=True,
        cwd=str(BASE_DIR),
        timeout=30,
        env=_build_subprocess_env(),
    )


def run_original_api(city: str) -> ApiResult:
    city = city.strip()
    if not city:
        raise ValueError("Vui lòng nhập tên thành phố.")

    completed = _run_api_script(city)
    output = "\n".join(filter(None, [(completed.stdout or "").strip(), (completed.stderr or "").strip()]))
    if completed.returncode != 0:
        raise RuntimeError("Không chạy được file API gốc.\n" + output)

    if not CSV_FILE.exists():
        raise FileNotFoundError("Không thấy file danhsachtt5ngay.csv.\n" + output)

    df = pd.read_csv(CSV_FILE)
    if df.empty:
        raise ValueError("File CSV không có dữ liệu.")

    return ApiResult(dataframe=df, message=output)


def _extract_api_key_from_writeexcel() -> str:
    text = API_FILE.read_text(encoding="utf-8")
    m = re.search(r'API_KEY\s*=\s*["\']([0-9a-fA-F]+)["\']', text)
    if not m:
        raise RuntimeError("Không tìm thấy API_KEY trong writeExcel.py")
    return m.group(1)

API_KEY = _extract_api_key_from_writeexcel()


def fetch_today_cities_vn(cities: list[str]) -> pd.DataFrame:
    results = []
    for city in cities:
        try:
            resp = requests.get(
                f"https://api.openweathermap.org/data/2.5/weather?q={city},VN&appid={API_KEY}&units=metric",
                timeout=10,
            )
            if resp.status_code != 200:
                raise RuntimeError(f"Lỗi API: {resp.status_code}")
            data = resp.json()
            desc = data.get("weather", [{}])[0].get("description", "")
            results.append({
                "Thành phố": data.get("name", city),
                "Nhiệt độ (°C)": data.get("main", {}).get("temp"),
                "Độ ẩm (%)": data.get("main", {}).get("humidity"),
                "Mức gió (m/s)": data.get("wind", {}).get("speed"),
                "Mô tả": WEATHER_TRANSLATIONS.get(desc, desc),
            })
        except Exception as exc:
            results.append({
                "Thành phố": city,
                "Nhiệt độ (°C)": None,
                "Độ ẩm (%)": None,
                "Mức gió (m/s)": None,
                "Mô tả": f"Lỗi: {exc}",
            })
    return pd.DataFrame(results)

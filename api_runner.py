"""
File trung gian để tích hợp API gốc vào giao diện.
KHÔNG sửa writeExcel.py.

Cách hoạt động:
1. Nhận tên thành phố từ giao diện.
2. Chạy writeExcel.py bằng subprocess và truyền city vào input().
3. Đọc file CSV mà writeExcel.py tạo ra: danhsachtt5ngay.csv.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
API_FILE = BASE_DIR / "writeExcel.py"
CSV_FILE = BASE_DIR / "danhsachtt5ngay.csv"


class ApiResult:
    def __init__(self, dataframe: pd.DataFrame, message: str):
        self.dataframe = dataframe
        self.message = message


def run_original_api(city: str) -> ApiResult:
    """Chạy file API gốc writeExcel.py mà không chỉnh sửa nội dung file đó."""
    city = city.strip()
    if not city:
        raise ValueError("Vui lòng nhập tên thành phố.")

    # Windows thường dùng mã hóa cp1252 cho subprocess.
    # Nếu nhập tên thành phố có dấu như "Hà Nội" hoặc API in emoji, cp1252 sẽ lỗi.
    # Dòng dưới ép subprocess dùng UTF-8 nhưng KHÔNG sửa file API gốc writeExcel.py.
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"

    '''
    
    completed = subprocess.run(
        [sys.executable, "-X", "utf8", f'{str(API_FILE)} {city}'],
        input=city + "\n",
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        cwd=str(BASE_DIR),
        timeout=30,
        env=env,
    )
    '''
     
    venv_python = os.path.join(".venv", "Scripts", "python.exe")
#C:\Users\DELL\Downloads\weather_dashboard_project (2)\weather_dashboard_project (2)\weather_dashboard_project\writeExcel.py
# Run your script using that specific interpreter
    completed = subprocess.run([venv_python, f"{str(API_FILE)}", f"{city}"] ) 
                   
    output = (completed.stdout or "") + "\n" + (completed.stderr or "")

    print(f"output = {output}")

    if completed.returncode != 0:
        raise RuntimeError("Không chạy được file API gốc.\n" + output)

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            "Không thấy file danhsachtt5ngay.csv. Có thể API bị lỗi hoặc tên thành phố không hợp lệ.\n"
            + output
        )

    df = pd.read_csv(CSV_FILE)
    if df.empty:
        raise ValueError("File CSV không có dữ liệu.")

    return ApiResult(dataframe=df, message=output.strip())

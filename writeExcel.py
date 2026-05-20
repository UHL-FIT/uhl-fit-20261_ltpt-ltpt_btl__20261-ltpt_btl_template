import requests
import pandas as pd
import sys

API_KEY = "45296858da08a043f326210576ac19a3"

input_city = sys.argv[1]

def get_weather_data(city : str):

    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url)

    if response.status_code == 200:

        data = response.json()

        forecast_list = []

        weather_translate = {
            "clear sky": "☀️ Trời quang",
            "few clouds": "🌤️ Ít mây",
            "scattered clouds": "⛅ Mây rải rác",
            "broken clouds": "☁️ Nhiều mây",
            "overcast clouds": "☁️ Trời nhiều mây",
            "light rain": "🌦️ Mưa nhẹ",
            "moderate rain": "🌧️ Mưa vừa",
            "heavy intensity rain": "⛈️ Mưa lớn"
        }

        # Lấy dữ liệu lúc 12:00 trưa mỗi ngày
        for item in data["list"]:

            if "12:00:00" in item["dt_txt"]:

                description = item["weather"][0]["description"]

                description_vi = weather_translate.get(description, description)

                forecast = {
                    "Thành phố": data["city"]["name"],
                    "Ngày": item["dt_txt"].split(" ")[0],
                    "Nhiệt độ (°C)": item["main"]["temp"],
                    "Độ ẩm (%)": item["main"]["humidity"],
                    "Mức gió (m/s)": item["wind"]["speed"],
                    "Mô tả": description_vi
                }

                forecast_list.append(forecast)

        df = pd.DataFrame(forecast_list)
        print(df)

        print("\nDự báo thời tiết 5 ngày tiếp theo:\n")
        print(df)

        df.to_csv("danhsachtt5ngay.csv", index=False, encoding="utf-8-sig")

        print("\nLưu forecast thành công!")

        return df

    else:
        raise Exception("Lỗi API")
    
get_weather_data(input_city)
# stage1/tools.py

import requests
import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

AMAP_API_KEY = os.getenv("AMAP_API_KEY")


def query_weather(city: str, day_index: int = 0) -> str:
    """
    day_index:
    0 = 今天
    1 = 明天
    2 = 后天
    """

    if not city or city.strip() == "":
        return "❌ 请输入城市名称"

    if not AMAP_API_KEY:
        return "❌ 未检测到 AMAP_API_KEY，请检查 .env 文件"

    try:
        url = "https://restapi.amap.com/v3/weather/weatherInfo"

        params = {
            "key": AMAP_API_KEY,
            "city": city,
            "extensions": "all"
        }

        response = requests.get(url, params=params, timeout=5)

        if response.status_code != 200:
            return f"❌ 请求失败，状态码：{response.status_code}"

        data = response.json()

        if data.get("status") != "1":
            return f"❌ 查询失败：{data.get('info', '未知错误')}"

        forecast = data["forecasts"][0]
        city_name = forecast["city"]
        casts = forecast["casts"]

        if day_index >= len(casts):
            return "❌ 无法获取该日期天气"

        weather_data = casts[day_index]

        date = weather_data["date"]
        dayweather = weather_data["dayweather"]
        nightweather = weather_data["nightweather"]
        daytemp = weather_data["daytemp"]
        nighttemp = weather_data["nighttemp"]

        return (
            f"{city_name} {date} 天气预报：\n"
            f"白天：{dayweather}，{daytemp}℃\n"
            f"夜晚：{nightweather}，{nighttemp}℃"
        )

    except Exception as e:
        return f"❌ 天气查询发生错误: {str(e)}"


def calculate_shipping(weight: float) -> str:
    """
    快递费计算工具
    规则：首重1kg 8元，续重每kg 2元
    """

    try:
        weight = float(weight)
    except ValueError:
        return "❌ 重量必须是数字"

    if weight <= 0:
        return "❌ 重量必须大于0"

    if weight <= 1:
        price = 8
    else:
        price = 8 + (weight - 1) * 2

    return f"{weight}kg 快递费用为 {round(price, 2)} 元"


def convert_usd_to_cny(usd: float) -> str:
    """
    汇率转换工具（固定汇率）
    """

    try:
        usd = float(usd)
    except ValueError:
        return "❌ 金额必须是数字"

    if usd <= 0:
        return "❌ 金额必须大于0"

    rate = 7.2
    cny = usd * rate

    return f"{usd} 美元 ≈ {round(cny, 2)} 人民币"
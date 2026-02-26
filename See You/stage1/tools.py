# stage1/tools.py

import requests
import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

AMAP_API_KEY = os.getenv("AMAP_API_KEY")


def query_weather(city: str) -> str:
    """
    调用高德天气 API 查询实时天气
    :param city: 城市名称（如 北京、上海）
    :return: 格式化后的天气信息字符串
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
            "extensions": "base"  # 查询实时天气
        }

        response = requests.get(url, params=params, timeout=5)

        if response.status_code != 200:
            return f"❌ 请求失败，状态码：{response.status_code}"

        data = response.json()

        # 高德返回 status=1 表示成功
        if data.get("status") != "1":
            return f"❌ 查询失败：{data.get('info', '未知错误')}"

        if not data.get("lives"):
            return "❌ 未找到该城市天气信息"

        weather_data = data["lives"][0]

        city_name = weather_data.get("city")
        weather = weather_data.get("weather")
        temperature = weather_data.get("temperature")
        humidity = weather_data.get("humidity")
        reporttime = weather_data.get("reporttime")

        result = (
            f"{city_name} 当前天气：{weather}\n"
            f"温度：{temperature}℃\n"
            f"湿度：{humidity}%\n"
            f"更新时间：{reporttime}"
        )

        return result

    except requests.exceptions.Timeout:
        return "❌ 请求超时，请检查网络"
    except requests.exceptions.RequestException as e:
        return f"❌ 网络请求异常: {str(e)}"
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
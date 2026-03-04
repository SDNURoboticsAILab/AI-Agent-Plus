# stage3/tools.py

import requests
import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

AMAP_API_KEY = os.getenv("AMAP_API_KEY")

def query_weather(city: str, day_index: int = 0) -> str:
    """
    查询指定城市的天气预报。
    参数:
    city: 城市名称（如 "北京"）
    day_index: 0代表今天，1代表明天，2代表后天
    返回: 包含城市、日期、天气现象和温度的详细字符串。
    """
    if not city or city.strip() == "":
        return "请输入城市名称"

    if not AMAP_API_KEY:
        return "未检测到 AMAP_API_KEY，请检查 .env 文件"

    try:
        url = "https://restapi.amap.com/v3/weather/weatherInfo"
        params = {
            "key": AMAP_API_KEY,
            "city": city,
            "extensions": "all"
        }
        response = requests.get(url, params=params, timeout=5)
        data = response.json()

        if data.get("status") != "1" or not data.get("forecasts"):
            return f"查询失败：无法找到 {city} 的天气信息"

        forecast = data["forecasts"][0]
        casts = forecast["casts"]

        if day_index >= len(casts):
            return "无法获取该日期天气，仅支持3天内查询"

        w = casts[day_index]
        return (
            f"城市：{forecast['city']}，日期：{w['date']}，"
            f"白天天气：{w['dayweather']}，白天温度：{w['daytemp']}℃，"
            f"夜晚天气：{w['nightweather']}，夜晚温度：{w['nighttemp']}℃。"
        )

    except Exception as e:
        return f"天气查询发生错误: {str(e)}"

def calculate_shipping(weight: float) -> str:
    """
    计算快递运费。计费规则：首重1kg为8元，超过1kg的部分每kg增加2元。
    参数:
    weight: 物品的重量，单位为kg（公斤）。
    返回: 包含重量和最终费用的描述。
    """
    try:
        weight = float(weight)
        if weight <= 0: return "重量必须大于0"
        
        price = 8 if weight <= 1 else 8 + (weight - 1) * 2
        return f"重量为 {weight}kg，计算出的快递费用为 {round(price, 2)} 元。"
    except:
        return "重量输入无效"

def convert_usd_to_cny(usd: float) -> str:
    """
    将美元金额转换成人民币金额。使用固定汇率 1美元 = 7.2人民币。
    参数:
    usd: 需要转换的美元数值。
    返回: 转换后的人民币金额描述。
    """
    try:
        usd = float(usd)
        if usd <= 0: return "金额必须大于0"
        
        rate = 7.2
        cny = usd * rate
        return f"{usd} 美元折合人民币约为 {round(cny, 2)} 元。"
    except:
        return "金额输入无效"

def write_memo(content: str, filename: str = "daily_report.txt") -> str:
    """
    将整理好的内容或报告保存到本地备忘录文件中。
    参数:
    content: 需要保存的文字内容。
    filename: 保存的文件名，默认为 'daily_report.txt'。
    返回: 保存成功的确认信息。
    """
    try:
        # 获取当前目录下保存
        with open(filename, "a", encoding="utf-8") as f:
            f.write("\n--- 新记录 ---\n")
            f.write(content)
            f.write("\n")
        return f"内容已成功保存至备忘录文件：{filename}"
    except Exception as e:
        return f"写入备忘录失败: {str(e)}"

# 供 Agent 获取所有工具信息的列表（如果你使用的是自定义 Agent）
tools_info = [
    {
        "name": "query_weather",
        "description": "查询城市天气。参数: city (str), day_index (int)",
        "func": query_weather
    },
    {
        "name": "calculate_shipping",
        "description": "计算运费。参数: weight (float)",
        "func": calculate_shipping
    },
    {
        "name": "convert_usd_to_cny",
        "description": "美元转人民币。参数: usd (float)",
        "func": convert_usd_to_cny
    },
    {
        "name": "write_memo",
        "description": "保存信息到备忘录。参数: content (str)",
        "func": write_memo
    }
]
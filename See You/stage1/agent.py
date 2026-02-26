# stage1/agent.py

import json
from llm import call_llm
from tools import query_weather, calculate_shipping, convert_usd_to_cny


def choose_tool(user_input: str) -> dict:
    """
    让 LLM 输出 JSON 格式：
    {
        "tool": "query_weather",
        "param": "北京"
    }
    """

    prompt = f"""
你是一个生活助手，只能使用以下工具：
1. query_weather(city)
2. calculate_shipping(weight)
3. convert_usd_to_cny(usd)

请根据用户输入，选择合适的工具，并严格按照 JSON 格式输出，且**不要解释，不要添加多余文本**：

{{"tool": "工具名", "param": "参数"}}

如果无法匹配任何工具，请输出：
{{"tool": "error", "param": "无法识别指令"}}

用户输入：{user_input}
"""

    result = call_llm(prompt)

    try:
        return json.loads(result)
    except json.JSONDecodeError:
        return {"tool": "error", "param": "LLM输出格式错误"}


def execute_tool(tool_name: str, param: str) -> str:

    if tool_name == "query_weather":
        return query_weather(param)

    elif tool_name == "calculate_shipping":
        return calculate_shipping(param)

    elif tool_name == "convert_usd_to_cny":
        return convert_usd_to_cny(param)

    else:
        return "❌ 未识别工具"


def run_agent(user_input: str) -> str:

    decision = choose_tool(user_input)

    tool_name = decision.get("tool")
    param = decision.get("param")

    if tool_name == "error":
        return "❌ LLM 输出解析失败"

    return execute_tool(tool_name, param)
# stage2/agent.py
import json
from llm import call_llm
from tools import query_weather, calculate_shipping, convert_usd_to_cny
from memory import MemoryManager

memory = MemoryManager()

def choose_tool(user_input: str):
    # -------- 模糊指令预处理规则 --------
    if "钱" in user_input and "美元" not in user_input:
        return {"tool": "ask_user", "param": "请输入要转换的美元金额"}

    if "天气" in user_input or "明天" in user_input or "后天" in user_input:
        last_city = memory.get_state("last_city")
        if last_city:
            return {"tool": "query_weather", "param": last_city}
        else:
            return {"tool": "ask_user", "param": "请输入要查询的城市"}

    # -------- LLM 辅助判断（兜底） --------
    system_prompt = """
    你是智能生活助手，只能使用以下工具：
    1. query_weather(city)
    2. calculate_shipping(weight)
    3. convert_usd_to_cny(usd)
    输出严格JSON:
    {"tool":"工具名","param":"参数"}
    如果参数缺失，请使用 ask_user。
    """
    messages = [{"role":"system","content":system_prompt}]
    messages += memory.get_history()
    messages.append({"role":"user","content":user_input})

    try:
        response = call_llm(messages)
        decision = json.loads(response)
    except:
        decision = {"tool":"error","param":"LLM输出解析错误"}

    return decision

def execute_tool(tool_name: str, param: str, user_input: str):
    if tool_name == "query_weather":
        last_city = memory.get_state("last_city")
        if not param:
            if last_city:
                param = last_city
            else:
                return "请输入要查询的城市"
        memory.update_state("last_city", param)

        day_index = 0
        if "明天" in user_input:
            day_index = 1
        elif "后天" in user_input:
            day_index = 2

        return query_weather(param, day_index)

    elif tool_name == "calculate_shipping":
        return calculate_shipping(param)
    elif tool_name == "convert_usd_to_cny":
        return convert_usd_to_cny(param)
    elif tool_name == "ask_user":
        return param
    else:
        return "❌ 未识别工具"

def run_agent(user_input: str):
    memory.add_message("user", user_input)
    decision = choose_tool(user_input)

    tool_name = decision.get("tool")
    param = decision.get("param")

    if tool_name == "error":
        result = "❌ LLM 输出解析失败，请重新输入"
    else:
        result = execute_tool(tool_name, param, user_input)

    memory.add_message("assistant", result)
    return result
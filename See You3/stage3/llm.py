# stage3/llm.py

import os
from dotenv import load_dotenv
from zhipuai import ZhipuAI

load_dotenv()

api_key = os.getenv("ZHIPU_AI_API_KEY")

if not api_key:
    raise ValueError("未检测到 ZHIPU_AI_API_KEY，请检查 .env 文件")

client = ZhipuAI(api_key=api_key)

def call_llm(messages: list, tools: list = None):
    """
    调用 LLM。
    参数:
    messages: 消息历史列表。
    tools: 可选。符合智谱AI格式的工具定义列表。
    
    返回:
    message 对象，包含 .content (回答内容) 或 .tool_calls (指令列表)。
    """
    
    params = {
        "model": "glm-4",  # 建议使用 glm-4，对工具调用支持更好
        "messages": messages,
    }
    
    # 如果传入了工具定义，则启用工具调用模式
    if tools:
        params["tools"] = tools
        params["tool_choice"] = "auto"

    response = client.chat.completions.create(**params)
    
    # 注意：这里返回的是整个 message 对象，而不仅仅是 content 字符串
    # 因为 Agent 需要根据 message 中是否有 tool_calls 来判断是继续执行工具还是直接回答。
    return response.choices[0].message
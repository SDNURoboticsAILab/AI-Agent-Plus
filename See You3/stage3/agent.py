# stage3/agent.py
import json
from llm import call_llm
from memory import MemoryManager
import tools  # 导入整个 tools 模块

memory = MemoryManager()

# 1. 定义智谱 AI 要求的工具描述格式 (Schema)
# LLM 会通过阅读这些描述来规划任务步骤
tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "query_weather",
            "description": "查询指定城市的天气预报。",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称，如 '北京'"},
                    "day_index": {"type": "integer", "description": "0代表今天，1代表明天，2代表后天"}
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_shipping",
            "description": "根据重量计算快递运费。",
            "parameters": {
                "type": "object",
                "properties": {
                    "weight": {"type": "number", "description": "物品重量，单位为kg"}
                },
                "required": ["weight"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "convert_usd_to_cny",
            "description": "将美元金额转换成人民币。",
            "parameters": {
                "type": "object",
                "properties": {
                    "usd": {"type": "number", "description": "美元数值"}
                },
                "required": ["usd"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_memo",
            "description": "将信息或整理好的报告保存到本地备忘录。当任务包含'记录'、'保存'或'生成报告'时使用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "需要保存的文本内容"},
                    "filename": {"type": "string", "description": "保存的文件名"}
                },
                "required": ["content"]
            }
        }
    }
]

# 映射工具名到具体的 Python 函数
TOOL_MAP = {
    "query_weather": tools.query_weather,
    "calculate_shipping": tools.calculate_shipping,
    "convert_usd_to_cny": tools.convert_usd_to_cny,
    "write_memo": tools.write_memo
}

def run_agent(user_input: str):
    """
    Agent 运行主循环。
    支持任务拆解、多工具依次执行、结果汇总。
    """
    # 1. 记录用户输入并准备上下文
    memory.add_message("user", user_input)
    
    # 这里的 system_prompt 是任务规划的核心指令
    system_prompt = (
        "你是一个全能生活助手。你可以通过调用多个工具来完成复杂任务。\n"
        "1. 任务拆解：如果用户需求复杂，请按逻辑拆解步骤并依次调用工具。\n"
        "2. 协作：如果一个工具的输出是另一个工具的输入，请准确传递参数。\n"
        "3. 总结：所有工具调用完成后，请根据所有过程数据，整理成一段自然、连贯的回复，不要简单罗列结果。"
    )

    # 初始化当前对话的消息序列
    current_messages = [{"role": "system", "content": system_prompt}]
    current_messages += memory.get_history()

    # 最大循环次数，防止死循环
    max_iterations = 5
    
    for i in range(max_iterations):
        # 2. 调用 LLM，询问下一步该做什么
        response_msg = call_llm(current_messages, tools=tools_schema)
        
        # 将 LLM 的回复加入当前上下文，保持思路连贯
        current_messages.append(response_msg.model_dump(exclude_none=True))

        # 检查是否需要调用工具
        if response_msg.tool_calls:
            print(f"--- [LLM 正在规划第 {i+1} 步操作] ---")
            
            # 处理 LLM 提出的所有工具调用（智谱 AI 可能在一次回复中提出多个调用）
            for tool_call in response_msg.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)
                
                print(f"正在执行工具: {func_name}, 参数: {func_args}")
                
                # 执行对应的函数
                func = TOOL_MAP.get(func_name)
                if func:
                    observation = func(**func_args)
                else:
                    observation = f"错误：未找到工具 {func_name}"
                
                print(f"执行结果: {observation}")

                # 将工具执行结果作为 Observation 反馈给 LLM
                current_messages.append({
                    "role": "tool",
                    "content": str(observation),
                    "tool_id": tool_call.id
                })
            
            # 循环继续，LLM 会根据 observation 决定是继续调工具还是给最终答案
            continue
        else:
            # 如果没有 tool_calls，说明 LLM 已经完成了任务规划并给出了最终总结
            final_answer = response_msg.content
            memory.add_message("assistant", final_answer)
            return final_answer

    return "任务步骤过多，Agent 自动停止以保护系统。"
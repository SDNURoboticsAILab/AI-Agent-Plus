# stage4/final_code/agent.py
import json
from llm import call_llm
from memory import MemoryManager
import tools  # 导入工具集

# 初始化全局记忆管理器
memory = MemoryManager()

# 1. 工具描述定义 (Schema) - 交付版需保持描述极其清晰
tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "query_weather",
            "description": "查询指定城市的天气预报。当用户询问天气、气温或是否需要带伞时使用。",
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
            "description": "根据物品重量计算快递运费。计费规则：1kg内8元，超过1kg部分每kg加2元。",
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
            "description": "将美元金额按照固定汇率(7.2)转换成人民币。",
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
            "description": "将汇总后的报告或关键信息保存到本地文件。用于'记录'、'存入'或'保存'指令。",
            "parameters": {
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "需要保存的完整文本内容"},
                    "filename": {"type": "string", "description": "保存的文件名，建议以.txt结尾"}
                },
                "required": ["content"]
            }
        }
    }
]

# 工具函数映射表
TOOL_MAP = {
    "query_weather": tools.query_weather,
    "calculate_shipping": tools.calculate_shipping,
    "convert_usd_to_cny": tools.convert_usd_to_cny,
    "write_memo": tools.write_memo
}

def run_agent(user_input: str):
    """
    交付版 Agent 核心逻辑循环 (ReAct)
    具备：异常捕获、多步规划、记忆同步、结果整理能力。
    """
    # 记录用户原始需求
    memory.add_message("user", user_input)
    
    # 任务规划的核心系统提示词
    system_prompt = (
        "你是一个专业且亲切的生活助手。请按以下原则工作：\n"
        "1. 规划：对于复杂任务，请合理拆解步骤并调用对应工具。\n"
        "2. 准确：如果用户提供的数据单位不符，请先在内部换算或询问清楚。\n"
        "3. 整合：所有工具执行完毕后，请将中间过程数据整理成一段连贯、有逻辑的回复给用户，严禁直接输出原始JSON结果。"
    )

    # 构造当前请求的上下文
    current_messages = [{"role": "system", "content": system_prompt}]
    current_messages += memory.get_history()

    # 最大思考深度（防止极端情况下的死循环）
    max_iterations = 6
    
    for i in range(max_iterations):
        try:
            # 2. 调用 LLM 获取决策
            response_msg = call_llm(current_messages, tools=tools_schema)
            
            # 将 LLM 的决策存入当前上下文（适配 SDK 的字典要求）
            current_messages.append(response_msg.model_dump(exclude_none=True))

            # 3. 检查是否需要执行行动 (Tool Calls)
            if response_msg.tool_calls:
                for tool_call in response_msg.tool_calls:
                    func_name = tool_call.function.name
                    
                    # 容错处理：解析参数
                    try:
                        func_args = json.loads(tool_call.function.arguments)
                    except Exception as e:
                        observation = f"参数解析错误: {str(e)}"
                    else:
                        # 容错处理：查找并执行工具
                        func = TOOL_MAP.get(func_name)
                        if func:
                            try:
                                observation = func(**func_args)
                            except Exception as e:
                                observation = f"工具执行失败: {str(e)}"
                        else:
                            observation = f"未定义工具: {func_name}"
                    
                    # 将执行结果反馈给 LLM
                    current_messages.append({
                        "role": "tool",
                        "content": str(observation),
                        "tool_id": tool_call.id
                    })
                
                # 继续下一轮循环，让 LLM 根据结果思考下一步
                continue
            
            else:
                # 4. 任务完成，LLM 给出最终总结内容
                final_answer = response_msg.content if response_msg.content else "任务已处理完成。"
                memory.add_message("assistant", final_answer)
                return final_answer

        except Exception as global_error:
            error_msg = f"Agent 运行遇到未知异常: {str(global_error)}"
            return error_msg

    return "抱歉，该任务过于复杂，已达到最大步数限制。建议您拆分需求后再试。"
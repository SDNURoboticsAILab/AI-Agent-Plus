# stage4/final_code/memory.py

class MemoryManager:
    """
    交付版对话记忆管理器
    支持：标准对话存储、工具调用元数据存储、上下文长度控制、状态持久化模拟。
    """
    def __init__(self):
        # 存储完整的消息对象列表（包含 user, assistant, tool 等角色）
        self.conversation_history = []
        
        # 业务状态记忆（用于辅助处理模糊意图或跨对话引用）
        self.session_state = {
            "last_city": None,
            "last_weight": None,
            "last_usd": None
        }

    def add_message(self, role, content=None, **kwargs):
        """
        增强型消息存储
        :param role: 角色名称 ('user', 'assistant', 'system', 'tool')
        :param content: 消息文本内容
        :param kwargs: 额外参数，用于存储智谱 AI 的 tool_calls 或 tool_id
        """
        message = {"role": role}
        if content is not None:
            message["content"] = content
        
        # 将额外的参数（如 tool_calls, tool_id）动态合并进消息对象
        message.update(kwargs)
        self.conversation_history.append(message)

    def get_history(self, limit=8):
        """
        获取最近的对话历史。
        交付优化：限制长度以防止 Token 溢出，并确保逻辑链条完整。
        :param limit: 返回最近的消息轮数
        """
        return self.conversation_history[-limit:]

    def update_state(self, key, value):
        """更新特定业务状态"""
        if key in self.session_state:
            self.session_state[key] = value

    def get_state(self, key):
        """获取特定业务状态"""
        return self.session_state.get(key)
    
    def clear(self):
        """
        重置所有记忆与状态。
        交付优化：确保 clear 操作能彻底初始化 Agent，方便重新开始测试。
        """
        self.conversation_history = []
        # 同时重置业务状态，防止上一次任务的城市或重量干扰下一次新任务
        self.session_state = {
            "last_city": None,
            "last_weight": None,
            "last_usd": None
        }
        return "✨ 记忆与状态已清空"
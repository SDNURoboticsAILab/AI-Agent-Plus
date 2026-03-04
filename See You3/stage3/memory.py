# stage3/memory.py

class MemoryManager:
    def __init__(self):
        # 存储完整的消息对象列表
        self.conversation_history = []
        # 依然保留状态记忆，用于模糊指令处理
        self.session_state = {
            "last_city": None,
            "last_weight": None,
            "last_usd": None
        }

    def add_message(self, role, content=None, **kwargs):
        """
        增强版存储：支持标准角色和额外参数（如 tool_calls, tool_id）
        """
        message = {"role": role}
        if content is not None:
            message["content"] = content
        
        # 将额外的参数（如 tool_calls 或 tool_id）存入消息对象
        message.update(kwargs)
        self.conversation_history.append(message)

    def get_history(self):
        # 只返回最后 10 条，防止上下文过长
        return self.conversation_history[-10:]

    def update_state(self, key, value):
        if key in self.session_state:
            self.session_state[key] = value

    def get_state(self, key):
        return self.session_state.get(key)
    
    def clear(self):
        self.conversation_history = []
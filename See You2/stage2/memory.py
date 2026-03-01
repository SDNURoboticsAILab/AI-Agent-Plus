# stage2/memory.py

class MemoryManager:
    def __init__(self):
        self.conversation_history = []
        self.session_state = {
            "last_city": None,
            "last_weight": None,
            "last_usd": None
        }

    def add_message(self, role, content):
        self.conversation_history.append(
            {"role": role, "content": content}
        )

    def get_history(self):
        return self.conversation_history

    def update_state(self, key, value):
        if key in self.session_state:
            self.session_state[key] = value

    def get_state(self, key):
        return self.session_state.get(key)
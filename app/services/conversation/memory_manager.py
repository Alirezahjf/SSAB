"""Memory Manager با خلاصه‌سازی خودکار"""
class MemoryManager:
    def __init__(self):
        self.sessions = {}

    def get_history(self, user_id: int, max_turns: int = 5) -> list:
        return self.sessions.get(user_id, [])[-max_turns*2:]

    def update(self, user_id: int, question: str, answer: str):
        if user_id not in self.sessions:
            self.sessions[user_id] = []
        self.sessions[user_id].append(("user", question))
        self.sessions[user_id].append(("ai", answer))

    def clear(self, user_id: int):
        if user_id in self.sessions:
            del self.sessions[user_id]

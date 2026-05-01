from dataclasses import dataclass, field
from typing import List

@dataclass
class Message:
    role: str  # "user", "assistant", "system"
    content: str

@dataclass
class Conversation:
    messages: List[Message] = field(default_factory=list)

    def add(self, role: str, content: str):
        self.messages.append(Message(role=role, content=content))

    def history_string(self) -> str:
        return "\n".join([f"{m.role}: {m.content}" for m in self.messages])
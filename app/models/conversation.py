"""
In-memory conversation store.

Limitation (documented, not hidden): this resets whenever the process/container
restarts, and on Lambda each warm container has its own memory. Fine for a demo
or short-lived sessions. To persist across restarts/instances, swap this for
DynamoDB or S3-backed storage — only this file needs to change, since routers
depend on the ConversationStore interface below, not on how it stores data.
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, List

from app.schemas.chat import Message


class ConversationStore:
    def __init__(self):
        self._conversations: Dict[str, List[Message]] = {}

    def create_conversation(self) -> str:
        conversation_id = str(uuid.uuid4())
        self._conversations[conversation_id] = []
        return conversation_id

    def get_history(self, conversation_id: str) -> List[Message]:
        return self._conversations.get(conversation_id, [])

    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        if conversation_id not in self._conversations:
            self._conversations[conversation_id] = []
        self._conversations[conversation_id].append(
            Message(role=role, content=content, timestamp=datetime.now(timezone.utc))
        )

    def exists(self, conversation_id: str) -> bool:
        return conversation_id in self._conversations

    def count(self) -> int:
        return len(self._conversations)


# Singleton store shared across requests within one process/container
conversation_store = ConversationStore()

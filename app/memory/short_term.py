from typing import Dict, List, Any
from app.utils.logger import logger


class ShortTermMemoryManager:
    """In-memory short-term conversation manager keyed by session_id."""

    def __init__(self):
        self._sessions: Dict[str, List[Dict[str, str]]] = {}

    def get_history(self, session_id: str = "default_session") -> List[Dict[str, str]]:
        """Returns list of message objects for session."""
        return self._sessions.get(session_id, [])

    def add_user_message(self, session_id: str, content: str):
        """Appends user message to session history."""
        if session_id not in self._sessions:
            self._sessions[session_id] = []
        self._sessions[session_id].append({"role": "user", "content": content})
        logger.debug(f"Added user message to session '{session_id}'")

    def add_assistant_message(self, session_id: str, content: str):
        """Appends assistant message to session history."""
        if session_id not in self._sessions:
            self._sessions[session_id] = []
        self._sessions[session_id].append({"role": "assistant", "content": content})
        logger.debug(f"Added assistant response to session '{session_id}'")

    def get_formatted_history(self, session_id: str = "default_session", max_messages: int = 10) -> str:
        """Formats session history as text string for LLM prompts."""
        history = self.get_history(session_id)
        if not history:
            return "No previous context."

        recent = history[-max_messages:]
        formatted = []
        for msg in recent:
            role = "User" if msg["role"] == "user" else "Assistant"
            formatted.append(f"{role}: {msg['content']}")
        return "\n".join(formatted)

    def clear_history(self, session_id: str = "default_session"):
        """Clears memory for session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            logger.info(f"Cleared memory for session '{session_id}'")


# Singleton instance
memory_manager = ShortTermMemoryManager()

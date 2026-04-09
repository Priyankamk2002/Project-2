"""
Session Manager Module
======================
Manages multi-turn conversation memory, context, and session state.
Provides structured history in Gemini-compatible format.
"""

from datetime import datetime
from modules.logger import get_logger

logger = get_logger(__name__)

MAX_HISTORY_TURNS = 20   # Keep last 20 turns to stay within token limits


class SessionManager:
    """
    Manages conversation session state.
    - Structured chat history
    - Context preservation across turns
    - Token usage tracking
    - Focus and level metadata
    """

    def __init__(self):
        self._history: list[dict] = []       # App display format
        self._gemini_history: list[dict] = [] # Gemini API format
        self._total_tokens: int = 0
        self.focus: str = "General Career Advice"
        self.level: str = "Early Career (1–3 yrs)"
        logger.info("New session created")

    # ── Message Management ─────────────────────────────────────────────────────
    def add_user_message(self, content: str):
        """Add a user message to session history."""
        timestamp = datetime.now().strftime("%H:%M")
        self._history.append({
            "role": "user",
            "content": content,
            "time": timestamp,
        })
        # Add to Gemini history format
        self._gemini_history.append({
            "role": "user",
            "parts": [{"text": content}],
        })
        self._trim_history()
        logger.debug(f"User message added. History length: {len(self._history)}")

    def add_assistant_message(self, content: str, tokens: int = 0):
        """Add an assistant response to session history."""
        timestamp = datetime.now().strftime("%H:%M")
        self._history.append({
            "role": "assistant",
            "content": content,
            "time": timestamp,
            "tokens": tokens,
        })
        # Add to Gemini history format
        self._gemini_history.append({
            "role": "model",
            "parts": [{"text": content}],
        })
        self._total_tokens += tokens
        self._trim_history()
        logger.debug(f"Assistant message added. Total tokens: {self._total_tokens}")

    # ── History Access ─────────────────────────────────────────────────────────
    def get_history(self) -> list[dict]:
        """Return full display history."""
        return self._history

    def get_gemini_history(self) -> list[dict]:
        """
        Return history in Gemini API format (excludes last user message
        since it's sent separately via chat.send_message).
        """
        # Return all but the last user message (sent separately)
        if self._gemini_history and self._gemini_history[-1]["role"] == "user":
            return self._gemini_history[:-1]
        return self._gemini_history

    def get_last_user_message(self) -> str | None:
        """Get the most recent user message."""
        for msg in reversed(self._history):
            if msg["role"] == "user":
                return msg["content"]
        return None

    # ── Context Settings ───────────────────────────────────────────────────────
    def set_focus(self, focus: str):
        """Update career focus area."""
        if focus != self.focus:
            self.focus = focus
            logger.info(f"Focus updated: {focus}")

    def set_level(self, level: str):
        """Update experience level."""
        if level != self.level:
            self.level = level
            logger.info(f"Level updated: {level}")

    # ── Stats ──────────────────────────────────────────────────────────────────
    def message_count(self) -> int:
        return len(self._history)

    def total_tokens(self) -> int:
        return self._total_tokens

    # ── History Management ─────────────────────────────────────────────────────
    def _trim_history(self):
        """Keep history within token limits by removing oldest turns."""
        max_messages = MAX_HISTORY_TURNS * 2  # Each turn = user + assistant
        if len(self._history) > max_messages:
            self._history = self._history[-max_messages:]
            self._gemini_history = self._gemini_history[-max_messages:]
            logger.debug("History trimmed to stay within token limits")

    def clear(self):
        """Reset session completely."""
        self._history = []
        self._gemini_history = []
        self._total_tokens = 0
        logger.info("Session cleared")

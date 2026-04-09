"""
Unit Tests — CareerCompass AI
Run: pytest tests/ -v
"""

import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from modules.session_manager import SessionManager
from prompts.career_prompts import PromptManager


# ── Session Manager Tests ──────────────────────────────────────────────────────
class TestSessionManager:
    def test_initial_state(self):
        s = SessionManager()
        assert s.message_count() == 0
        assert s.total_tokens() == 0

    def test_add_user_message(self):
        s = SessionManager()
        s.add_user_message("How do I write a resume?")
        assert s.message_count() == 1
        assert s.get_last_user_message() == "How do I write a resume?"

    def test_add_assistant_message(self):
        s = SessionManager()
        s.add_user_message("Hello")
        s.add_assistant_message("Hi there!", tokens=50)
        assert s.message_count() == 2
        assert s.total_tokens() == 50

    def test_clear_resets_state(self):
        s = SessionManager()
        s.add_user_message("Test")
        s.add_assistant_message("Response", tokens=100)
        s.clear()
        assert s.message_count() == 0
        assert s.total_tokens() == 0

    def test_gemini_history_excludes_last_user(self):
        s = SessionManager()
        s.add_user_message("First question")
        s.add_assistant_message("First answer")
        s.add_user_message("Second question")
        # Gemini history should not include the last user message
        history = s.get_gemini_history()
        assert len(history) == 2
        assert history[-1]["role"] == "model"

    def test_set_focus(self):
        s = SessionManager()
        s.set_focus("Interview Preparation")
        assert s.focus == "Interview Preparation"

    def test_set_level(self):
        s = SessionManager()
        s.set_level("Senior (8+ yrs)")
        assert s.level == "Senior (8+ yrs)"

    def test_history_trim(self):
        s = SessionManager()
        # Add more than MAX_HISTORY_TURNS * 2 messages
        for i in range(25):
            s.add_user_message(f"Question {i}")
            s.add_assistant_message(f"Answer {i}", tokens=10)
        assert s.message_count() <= 40  # Should be trimmed


# ── Prompt Manager Tests ───────────────────────────────────────────────────────
class TestPromptManager:
    def test_builds_system_prompt(self):
        pm = PromptManager()
        prompt = pm.build_system_prompt("Resume & CV Review", "Early Career (1–3 yrs)")
        assert "CareerCompass" in prompt
        assert "resume" in prompt.lower()
        assert "1-3 years" in prompt or "Early Career" in prompt

    def test_all_focuses_produce_prompts(self):
        pm = PromptManager()
        for focus in pm.get_available_focuses():
            prompt = pm.build_system_prompt(focus, "Mid-Level (4–8 yrs)")
            assert len(prompt) > 200, f"Prompt too short for focus: {focus}"

    def test_all_levels_produce_prompts(self):
        pm = PromptManager()
        for level in pm.get_available_levels():
            prompt = pm.build_system_prompt("General Career Advice", level)
            assert level in prompt or level.split(" ")[0] in prompt

    def test_unknown_focus_falls_back(self):
        pm = PromptManager()
        prompt = pm.build_system_prompt("Unknown Focus Area", "Early Career (1–3 yrs)")
        assert "career" in prompt.lower()

    def test_prompt_contains_domain_constraints(self):
        pm = PromptManager()
        prompt = pm.build_system_prompt("Salary Negotiation", "Senior (8+ yrs)")
        assert "BEHAVIORAL RULES" in prompt or "actionable" in prompt.lower()

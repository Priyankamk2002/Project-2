"""
Gemini API Client Module
========================
Handles all interactions with Google Gemini GenAI API.
Separated from UI code for clean architecture.
"""

import google.generativeai as genai
from modules.logger import get_logger
from prompts.career_prompts import PromptManager

logger = get_logger(__name__)


class GeminiClient:
    """
    Production-grade Gemini API client.
    - Secure API key handling
    - Structured request/response
    - Exception handling with fallbacks
    - Token usage tracking
    - Modular prompt injection
    """

    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        if not api_key or api_key == "your_gemini_api_key_here":
            raise ValueError(
                "GEMINI_API_KEY is not set. "
                "Add it to your .env file: GEMINI_API_KEY=your_actual_key"
            )

        genai.configure(api_key=api_key)
        self.model_name = model
        self.prompt_manager = PromptManager()

        # Generation config — optimized for career advice
        self.generation_config = genai.GenerationConfig(
            temperature=0.7,          # Balanced creativity vs accuracy
            top_p=0.9,
            top_k=40,
            max_output_tokens=1024,   # Token optimization
            candidate_count=1,
        )

        # Safety settings — professional context
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT",        "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH",       "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        ]

        logger.info(f"GeminiClient initialized with model: {model}")

    # ── Core Generation ────────────────────────────────────────────────────────
    def generate(
        self,
        user_message: str,
        history: list[dict],
        focus: str = "General Career Advice",
        level: str = "Early Career (1–3 yrs)",
    ) -> dict:
        """
        Generate a response using Gemini with full conversation context.

        Args:
            user_message: Latest user input
            history: Prior conversation turns (Gemini format)
            focus: Career advising focus area
            level: User's experience level

        Returns:
            {"text": str, "tokens": int, "finish_reason": str}
        """
        try:
            system_prompt = self.prompt_manager.build_system_prompt(focus, level)

            model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings,
                system_instruction=system_prompt,
            )

            # Start or continue chat session with history
            chat = model.start_chat(history=history)

            logger.info(f"Sending message to Gemini | Focus: {focus} | Level: {level} | Tokens est: {len(user_message.split())}")

            response = chat.send_message(user_message)

            # Extract token usage
            tokens_used = 0
            if hasattr(response, "usage_metadata") and response.usage_metadata:
                tokens_used = (
                    getattr(response.usage_metadata, "total_token_count", 0) or
                    getattr(response.usage_metadata, "candidates_token_count", 0)
                )

            result = {
                "text": response.text,
                "tokens": tokens_used,
                "finish_reason": str(response.candidates[0].finish_reason) if response.candidates else "STOP",
            }

            logger.info(f"Response received. Tokens: {tokens_used} | Finish: {result['finish_reason']}")
            return result

        except genai.types.BlockedPromptException as e:
            logger.warning(f"Prompt blocked by safety filters: {e}")
            return {
                "text": "I'm unable to respond to that query as it was flagged by safety filters. Please rephrase your question.",
                "tokens": 0,
                "finish_reason": "SAFETY",
            }
        except genai.types.StopCandidateException as e:
            logger.warning(f"Generation stopped: {e}")
            return {
                "text": "My response was cut short. Please try asking a more specific question.",
                "tokens": 0,
                "finish_reason": "STOP",
            }
        except Exception as e:
            logger.error(f"Gemini API error: {type(e).__name__}: {e}")
            # Fallback response
            return {
                "text": self._fallback_response(focus),
                "tokens": 0,
                "finish_reason": "ERROR",
            }

    # ── Fallback ───────────────────────────────────────────────────────────────
    def _fallback_response(self, focus: str) -> str:
        fallbacks = {
            "Resume & CV Review": "I'm temporarily unavailable. For resume tips: use strong action verbs, quantify achievements, and tailor each application.",
            "Interview Preparation": "I'm temporarily unavailable. Key interview tip: Use the STAR method (Situation, Task, Action, Result) for behavioral questions.",
            "Salary Negotiation": "I'm temporarily unavailable. Salary tip: Always research market rates on Glassdoor/LinkedIn before negotiating.",
        }
        return fallbacks.get(
            focus,
            "⚠️ I'm temporarily unavailable. Please check your API key configuration and try again in a moment."
        )

    # ── Health Check ───────────────────────────────────────────────────────────
    def health_check(self) -> bool:
        """Verify API connectivity."""
        try:
            model = genai.GenerativeModel(self.model_name)
            model.generate_content("Hello")
            return True
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

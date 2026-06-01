"""
Client wrapper for the Google Gemini API.
Handles LLM interaction with optimized settings for fast,
concise responses within the RAG pipeline.
"""

import google.generativeai as genai

from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class GeminiClient:
    """
    Gemini API client.
    Designed to be instantiated once at startup with the API key configured,
    and reused for all subsequent requests.
    """

    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)

        self.generation_config = genai.GenerationConfig(
            max_output_tokens=settings.MAX_OUTPUT_TOKENS,
            temperature=settings.TEMPERATURE,
        )

        logger.info(f"Gemini client initialized: model={settings.GEMINI_MODEL}")

    async def generate(self, prompt: str) -> str:
        """
        Generates a response from the Gemini model.

        Args:
            prompt: Fully constructed RAG prompt.

        Returns:
            Generated text response.
        """
        try:
            response = await self.model.generate_content_async(
                prompt,
                generation_config=self.generation_config,
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return "I'm sorry, I encountered an error while generating a response. Please try again."

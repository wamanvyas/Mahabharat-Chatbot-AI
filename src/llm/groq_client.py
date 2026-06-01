import os
import asyncio
from groq import AsyncGroq
from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class GroqClient:
    """Wrapper for Groq API for low-latency LLM inference."""
    
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.model_name = settings.GROQ_MODEL
        if not self.api_key:
            logger.error("❌ Groq API Key not found in settings!")
            self.client = None
        else:
            self.client = AsyncGroq(api_key=self.api_key)
            logger.info(f"✅ Groq client initialized: model={self.model_name}")

    async def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """Generates a response from Groq LLM."""
        if not self.client:
            return "Groq client not initialized."

        try:
            chat_completion = await self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                model=self.model_name,
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_OUTPUT_TOKENS,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            logger.error(f"❌ Groq API error: {e}")
            return f"I'm sorry, I encountered an error while generating a response via Groq. Details: {e}"

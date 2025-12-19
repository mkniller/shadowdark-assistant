"""
LM Studio API client using OpenAI SDK
"""

from openai import AsyncOpenAI
from config import settings
import logging

logger = logging.getLogger(__name__)


class LMStudioClient:
    """Client for LM Studio's OpenAI-compatible API"""

    def __init__(self):
        self.client = AsyncOpenAI(
            base_url=settings.LM_STUDIO_URL,
            api_key="not-needed"  # LM Studio doesn't require API key
        )

    async def generate(self, prompt: str, max_tokens: int = None) -> str:
        """
        Generate a response using LM Studio

        Args:
            prompt: The prompt to send to the model
            max_tokens: Maximum tokens in response (defaults to settings)

        Returns:
            Generated text response
        """
        if max_tokens is None:
            max_tokens = settings.MAX_TOKENS

        try:
            response = await self.client.chat.completions.create(
                model=settings.LM_STUDIO_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant for the Shadowdark tabletop RPG."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=max_tokens,
                temperature=settings.TEMPERATURE,
                stream=False
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Error calling LM Studio: {e}")
            raise

    async def check_connection(self) -> bool:
        """
        Check if LM Studio is accessible

        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Try to list models
            models = await self.client.models.list()
            return True
        except:
            return False

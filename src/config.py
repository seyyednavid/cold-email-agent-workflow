"""Application configuration loaded from environment variables."""

import os

from dotenv import load_dotenv


load_dotenv()


class AppConfig:
    """Store application settings loaded from the environment."""

    app_name: str = os.getenv("APP_NAME", "Cold Email MCP Assistant")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    tavily_api_key: str | None = os.getenv("TAVILY_API_KEY")

    @classmethod
    def has_openai_key(cls) -> bool:
        """Return True when a real OpenAI API key is configured."""
        return bool(
            cls.openai_api_key
            and cls.openai_api_key.strip()
            and cls.openai_api_key != "your_openai_api_key_here"
        )
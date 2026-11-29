import os
from typing import Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv()

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_CHAT_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
DEFAULT_EMBEDDING_MODEL = os.getenv(
    "OPENROUTER_EMBEDDING_MODEL", "openai/text-embedding-3-small"
)


def get_openrouter_api_key() -> str:
    """Return the OpenRouter API key from the environment."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENROUTER_API_KEY is not set. Please add it to your .env file."
        )
    return api_key


def get_chat_llm(model: Optional[str] = None, **kwargs) -> ChatOpenAI:
    """Create a ChatOpenAI instance routed through OpenRouter."""
    return ChatOpenAI(
        model=model or DEFAULT_CHAT_MODEL,
        api_key=get_openrouter_api_key(),
        base_url=OPENROUTER_BASE_URL,
        **kwargs,
    )


def get_embeddings(model: Optional[str] = None, **kwargs) -> OpenAIEmbeddings:
    """Create an OpenAIEmbeddings instance routed through OpenRouter."""
    return OpenAIEmbeddings(
        model=model or DEFAULT_EMBEDDING_MODEL,
        api_key=get_openrouter_api_key(),
        base_url=OPENROUTER_BASE_URL,
        check_embedding_ctx_length=False,
        **kwargs,
    )

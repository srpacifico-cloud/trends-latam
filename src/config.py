import os
from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "deepseek").lower()
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")

PROVIDER_CONFIGS = {
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
    },
    "deepseek": {
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-chat",
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "model": "llama3",
    },
    "google": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.0-flash",
    },
}


def get_llm_config(api_key_override: str = "", provider_override: str = "") -> dict:
    provider = (provider_override or LLM_PROVIDER).lower()
    config = PROVIDER_CONFIGS.get(provider, PROVIDER_CONFIGS["deepseek"])

    api_key = api_key_override or LLM_API_KEY or os.getenv(f"LLM_API_KEY_{provider.upper()}", "")

    return {
        "api_key": api_key,
        "base_url": LLM_BASE_URL or config["base_url"],
        "model": LLM_MODEL or config["model"],
        "provider": provider,
    }

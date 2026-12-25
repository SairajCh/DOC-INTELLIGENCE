import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

DEFAULT_EMBEDDING_MODELS = {
    "huggingface": "BAAI/bge-small-en-v1.5",
    "openai": "text-embedding-3-small",
}

DEFAULT_CHAT_MODELS = {
    "gemini": "gemini-3.5-flash-lite",
    "openai": "gpt-4.1-mini",
}

# Place for storing all reusable project settings in one place
@dataclass(frozen=True)
class AppSettings:
    project_root: Path
    raw_data_dir: Path
    processed_data_dir: Path
    output_data_dir: Path
    openai_api_key: str | None
    google_api_key: str | None
    embedding_provider: str
    embedding_model: str
    chat_provider: str
    chat_model: str
    retrieval_distance_threshold: float

# Load AppSettings
def load_settings() -> AppSettings:
    project_root = Path(__file__).resolve().parents[2]
    load_dotenv(project_root / ".env")

    # "huggingface" = free local model, "openai" = paid API (needs OPENAI_API_KEY)
    embedding_provider = os.getenv("EMBEDDING_PROVIDER", "huggingface").lower()
    default_embedding_model = DEFAULT_EMBEDDING_MODELS.get(embedding_provider)
    if default_embedding_model is None:
        raise ValueError(
            f"Unknown EMBEDDING_PROVIDER '{embedding_provider}'. "
            f"Use one of: {', '.join(DEFAULT_EMBEDDING_MODELS)}"
        )

    # "gemini" = free Google AI Studio key, "openai" = paid API
    chat_provider = os.getenv("CHAT_PROVIDER", "gemini").lower()
    default_chat_model = DEFAULT_CHAT_MODELS.get(chat_provider)
    if default_chat_model is None:
        raise ValueError(
            f"Unknown CHAT_PROVIDER '{chat_provider}'. "
            f"Use one of: {', '.join(DEFAULT_CHAT_MODELS)}"
        )

    return AppSettings(
        project_root=project_root,
        raw_data_dir=project_root / "data" / "raw",
        processed_data_dir=project_root / "data" / "processed",
        output_data_dir=project_root / "data" / "output",
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        embedding_provider=embedding_provider,
        embedding_model=os.getenv("EMBEDDING_MODEL", default_embedding_model),
        chat_provider=chat_provider,
        chat_model=os.getenv("CHAT_MODEL", default_chat_model),
        retrieval_distance_threshold=float(
            os.getenv("RETRIEVAL_DISTANCE_THRESHOLD", "1.25")
        )
    )

# Validate Open AI Settings
def validate_openai_settings(settings: AppSettings) -> bool:
    return bool(settings.openai_api_key)

# Check that the API key for the chosen chat provider is set
def validate_chat_settings(settings: AppSettings) -> bool:
    if settings.chat_provider == "gemini":
        return bool(settings.google_api_key)
    return validate_openai_settings(settings)
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./interactive_agent.db"
    LLM_API_URL: str = "https://aillm/chat/completion"
    LLM_MODEL: str = "model_name"
    LLM_MAX_TOKENS: int = 32680
    LLM_TEMPERATURE: float = 0

    class Config:
        env_file = ".env"


settings = Settings()

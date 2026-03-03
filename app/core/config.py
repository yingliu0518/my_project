from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./interactive_agent.db"
    LLM_API_URL: str = "https://api.llm.com/v1/chat/completions"
    LLM_MODEL: str = "GLM5.0"
    LLM_MAX_TOKENS: int = 32680
    LLM_TEMPERATURE: float = 0

    class Config:
        env_file = ".env"


settings = Settings()

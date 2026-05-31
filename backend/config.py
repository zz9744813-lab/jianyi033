"""AutoNovel Configuration — 支持多 API 提供商"""
import os
from pydantic_settings import BaseSettings


class AgentConfig:
    """每个 Agent 的模型配置"""
    def __init__(self, name: str, api_base: str, api_key: str, model: str, temperature: float = 0.8):
        self.name = name
        self.api_base = api_base
        self.api_key = api_key
        self.model = model
        self.temperature = temperature


class Settings(BaseSettings):
    # 数据库
    database_url: str = "sqlite+aiosqlite:///./data/autonovel.db"

    # 默认 API（兜底）
    default_api_base: str = os.getenv("DEFAULT_API_BASE", "https://api.openai.com/v1")
    default_api_key: str = os.getenv("DEFAULT_API_KEY", "")
    default_model: str = os.getenv("DEFAULT_MODEL", "gpt-4o")

    # 各 Agent 可独立配置 API，不配就用 default
    director_api_base: str = os.getenv("DIRECTOR_API_BASE", "")
    director_api_key: str = os.getenv("DIRECTOR_API_KEY", "")
    director_model: str = os.getenv("DIRECTOR_MODEL", "")

    worldbuilder_api_base: str = os.getenv("WORLDBUILDER_API_BASE", "")
    worldbuilder_api_key: str = os.getenv("WORLDBUILDER_API_KEY", "")
    worldbuilder_model: str = os.getenv("WORLDBUILDER_MODEL", "")

    character_api_base: str = os.getenv("CHARACTER_API_BASE", "")
    character_api_key: str = os.getenv("CHARACTER_API_KEY", "")
    character_model: str = os.getenv("CHARACTER_MODEL", "")

    plot_api_base: str = os.getenv("PLOT_API_BASE", "")
    plot_api_key: str = os.getenv("PLOT_API_KEY", "")
    plot_model: str = os.getenv("PLOT_MODEL", "")

    writer_api_base: str = os.getenv("WRITER_API_BASE", "")
    writer_api_key: str = os.getenv("WRITER_API_KEY", "")
    writer_model: str = os.getenv("WRITER_MODEL", "")

    editor_api_base: str = os.getenv("EDITOR_API_BASE", "")
    editor_api_key: str = os.getenv("EDITOR_API_KEY", "")
    editor_model: str = os.getenv("EDITOR_MODEL", "")

    summarizer_api_base: str = os.getenv("SUMMARIZER_API_BASE", "")
    summarizer_api_key: str = os.getenv("SUMMARIZER_API_KEY", "")
    summarizer_model: str = os.getenv("SUMMARIZER_MODEL", "")

    # 生成参数
    chapter_min_words: int = int(os.getenv("CHAPTER_MIN_WORDS", "2000"))
    chapter_max_words: int = int(os.getenv("CHAPTER_MAX_WORDS", "5000"))
    max_chapters: int = int(os.getenv("MAX_CHAPTERS", "50"))

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def get_agent_config(self, agent_name: str) -> AgentConfig:
        """获取指定 Agent 的配置，未配置的 fallback 到 default"""
        prefix = agent_name.upper()
        api_base = getattr(self, f"{prefix}_api_base", "") or self.default_api_base
        api_key = getattr(self, f"{prefix}_api_key", "") or self.default_api_key
        model = getattr(self, f"{prefix}_model", "") or self.default_model
        temp_map = {
            "director": 0.7,
            "worldbuilder": 0.8,
            "character": 0.8,
            "plot": 0.7,
            "writer": 0.9,
            "editor": 0.5,
            "summarizer": 0.3,
        }
        return AgentConfig(
            name=agent_name,
            api_base=api_base,
            api_key=api_key,
            model=model,
            temperature=temp_map.get(agent_name, 0.7),
        )


settings = Settings()

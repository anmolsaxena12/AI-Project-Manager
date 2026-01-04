"""Configuration management for the AI Project Manager."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Google Gemini
    gemini_api_key: str
    
    # Jira
    jira_server: str
    jira_email: str
    jira_api_token: str
    
    # GitHub
    github_token: str
    github_org: Optional[str] = None
    
    # Application
    log_level: str = "INFO"
    max_concurrent_agents: int = 4
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()


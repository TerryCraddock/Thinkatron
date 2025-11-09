from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Ollama Configuration
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "gemma3:4b"

    # MCP Configuration
    MCP_SERVER_PATH: str = "/home/terry/mcp/web-search-mcp-0.3.2/dist/index.js"

    # Database Configuration
    DATABASE_URL: str = "sqlite:///./research_agent.db"

    # API Configuration
    API_V1_STR: str = "/api/v1"

    # Research Configuration
    MAX_SEARCH_RESULTS: int = 20
    DEFAULT_REPORT_LENGTH: int = 10  # pages

    # Academic Search APIs
    ARXIV_BASE_URL: str = "http://export.arxiv.org/api/query"
    PUBMED_BASE_URL: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    CROSSREF_BASE_URL: str = "https://api.crossref.org"

    class Config:
        env_file = ".env"

settings = Settings()
"""
System settings.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv


# Load .env from the backend directory
backend_dir = Path(__file__).parent.parent
env_path = backend_dir / ".env"
load_dotenv(env_path)


@dataclass
class Config:
    """Application settings."""
    
    # API Keys
    brapi_api_key: str = ""
    anthropic_api_key: str = ""
    
    # Server
    host: str = "0.0.0.0"
    port: int = 9000
    debug: bool = True
    
    # Cache
    cache_duration: int = 300  # 5 minutes
    
    # Limits
    max_stocks_per_request: int = 10
    max_ai_batch: int = 5
    
    # Timeouts
    api_timeout: int = 15
    
    # Version
    version: str = "5.0"


def get_config() -> Config:
    """Return configuration loaded from the environment."""
    return Config(
        brapi_api_key=os.getenv("BRAPI_API_KEY", ""),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "9000")),
        debug=os.getenv("DEBUG", "true").lower() == "true",
        cache_duration=int(os.getenv("CACHE_DURATION", "300")),
    )

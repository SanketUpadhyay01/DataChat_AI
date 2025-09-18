"""
DataChat AI - Configuration Management
YASH Technologies - Intelligent Data Analytics Platform
"""
import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings(BaseSettings):
    """Application settings configuration."""
    
    # Environment
    ENVIRONMENT: str = "development"
    
    # Azure OpenAI Configuration
    AZURE_OPENAI_ENDPOINT: str
    AZURE_OPENAI_API_KEY: str
    AZURE_OPENAI_API_VERSION: str = "2024-12-01-preview"
    AZURE_OPENAI_DEPLOYMENT: str = "gpt-4o"
    AZURE_OPENAI_MODEL_NAME: str = "gpt-4o"
    
    # Azure Synapse Configuration
    SYNAPSE_SERVER: str
    SYNAPSE_DATABASE: str
    SYNAPSE_DRIVER: str = "{ODBC Driver 17 for SQL Server}"
    SYNAPSE_CLIENT_ID: str
    SYNAPSE_CLIENT_SECRET: str
    SYNAPSE_TENANT_ID: str
    SYNAPSE_AUTHENTICATION: str = "ActiveDirectoryServicePrincipal"
    
    # Application Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "datachat_ai.log"
    SESSION_DB_PATH: str = "datachat_sessions.db"
    
    # API Configuration
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    FRONTEND_HOST: str = "0.0.0.0"
    FRONTEND_PORT: int = 8501
    
    # Security Configuration
    API_SECRET_KEY: str = "your-secret-key-change-in-production"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:8501", "http://127.0.0.1:8501"]
    
    # Cache Configuration
    SCHEMA_CACHE_TTL: int = 3600
    
    @property
    def azure_openai_config(self) -> dict:
        """Get Azure OpenAI configuration dictionary."""
        return {
            'endpoint': self.AZURE_OPENAI_ENDPOINT,
            'api_key': self.AZURE_OPENAI_API_KEY,
            'api_version': self.AZURE_OPENAI_API_VERSION,
            'deployment': self.AZURE_OPENAI_DEPLOYMENT,
            'model_name': self.AZURE_OPENAI_MODEL_NAME
        }
    
    @property
    def synapse_config(self) -> dict:
        """Get Azure Synapse configuration dictionary."""
        return {
            'server': self.SYNAPSE_SERVER,
            'database': self.SYNAPSE_DATABASE,
            'driver': self.SYNAPSE_DRIVER,
            'client_id': self.SYNAPSE_CLIENT_ID,
            'client_secret': self.SYNAPSE_CLIENT_SECRET,
            'tenant_id': self.SYNAPSE_TENANT_ID,
            'authentication': self.SYNAPSE_AUTHENTICATION
        }
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
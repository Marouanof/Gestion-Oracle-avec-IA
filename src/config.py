"""Configuration management for Oracle AI Platform"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Centralized configuration"""
    
    # Oracle Database
    ORACLE_HOST = os.getenv("ORACLE_HOST", "localhost")
    ORACLE_PORT = int(os.getenv("ORACLE_PORT", "1521"))
    ORACLE_SERVICE = os.getenv("ORACLE_SERVICE", "ORCL")
    ORACLE_USER = os.getenv("ORACLE_USER", "")
    ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD", "")
    
    # Mock Data Mode
    USE_MOCK_DATA = os.getenv("USE_MOCK_DATA", "True").lower() == "true"
    
    # LLM Configuration
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")
    GROQ_API_KEYS = [k.strip() for k in os.getenv("GROQ_API_KEY", "").split(",") if k.strip()]
    GROQ_API_KEY = GROQ_API_KEYS[0] if GROQ_API_KEYS else ""
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    
    # ChromaDB
    CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
    
    # Application
    STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")


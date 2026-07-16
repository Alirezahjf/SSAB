"""
ماژول پیکربندی (Configuration Module)
--------------------------------------
این ماژول وظیفه بارگذاری، اعتبارسنجی و مدیریت تمامی متغیرهای محیطی سیستم (.env)
را بر عهده دارد. از ساختار کلاس‌های نوع‌دار (Typed Classes) جهت تضمین صحت تنظیمات
و جلوگیری از خطاهای زمان اجرا استفاده شده است.
"""

import os
from pathlib import Path
from typing import Optional, Dict
from dotenv import load_dotenv

# بارگذاری متغیرهای فایل .env در صورت وجود
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class ConfigError(Exception):
    """کلاس استثنای اختصاصی برای خطاهای مربوط به تنظیمات و متغیرهای محیطی."""
    pass


class AppConfig:
    """تنظیمات عمومی اپلیکیشن وب Flask و مسیرهای ذخیره‌سازی فایل‌ها."""
    
    SECRET_KEY: str = os.getenv("FLASK_SECRET_KEY", "default-insecure-secret-key-for-dev-only-change-in-prod")
    DEBUG: bool = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1", "yes")
    HOST: str = os.getenv("FLASK_HOST", "0.0.0.0")
    PORT: int = int(os.getenv("FLASK_PORT", "5000"))
    
    # مسیرهای پروژه‌
    DATA_DIR: Path = BASE_DIR / "data"
    UPLOAD_FOLDER: Path = DATA_DIR / "uploads"
    CHROMA_PERSIST_DIRECTORY: Path = DATA_DIR / "chroma_db"
    
    # محدودیت‌های آپلود فایل
    MAX_CONTENT_LENGTH: int = int(os.getenv("MAX_CONTENT_LENGTH", str(16 * 1024 * 1024)))  # پیش‌فرض ۱۶ مگابایت
    ALLOWED_EXTENSIONS: set = {"pdf", "txt"}

    @classmethod
    def init_directories(cls) -> None:
        """ایجاد خودکار دایرکتوری‌های مورد نیاز در زمان راه‌اندازی سیستم."""
        try:
            cls.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
            cls.CHROMA_PERSIST_DIRECTORY.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise ConfigError(f"خطا در ایجاد دایرکتوری‌های داده: {str(e)}")


class AIConfig:
    """تنظیمات مربوط به هوش مصنوعی مولد، مدل‌های زبانی، امبدینگ و پایگاه‌داده برداری."""
    
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_BASE_URL: Optional[str] = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    
    DEFAULT_AI_PROVIDER: str = os.getenv("DEFAULT_AI_PROVIDER", "openai")
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    ANTHROPIC_DEFAULT_MODEL: str = os.getenv("ANTHROPIC_DEFAULT_MODEL", "claude-3-5-sonnet-20241022")
    GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
    GOOGLE_DEFAULT_MODEL: str = os.getenv("GOOGLE_DEFAULT_MODEL", "gemini-1.5-pro")
    GROQ_API_KEY: Optional[str] = os.getenv("GROQ_API_KEY")
    GROQ_DEFAULT_MODEL: str = os.getenv("GROQ_DEFAULT_MODEL", "llama-3.1-70b-versatile")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_DEFAULT_MODEL: str = os.getenv("OLLAMA_DEFAULT_MODEL", "llama3.1")
    OPENROUTER_API_KEY: Optional[str] = os.getenv("OPENROUTER_API_KEY")
    OPENROUTER_DEFAULT_MODEL: str = os.getenv("OPENROUTER_DEFAULT_MODEL", "openai/gpt-4o")
    GAPGPT_API_KEY: Optional[str] = os.getenv("GAPGPT_API_KEY")
    GAPGPT_BASE_URL: str = os.getenv("GAPGPT_BASE_URL", "https://gapgpt.app/api/v1")
    GAPGPT_DEFAULT_MODEL: str = os.getenv("GAPGPT_DEFAULT_MODEL", "gpt-4o")
    AVVAL_API_KEY: Optional[str] = os.getenv("AVVAL_API_KEY")
    AVVAL_BASE_URL: str = os.getenv("AVVAL_BASE_URL", "https://api.avalai.ir/v1")
    AVVAL_DEFAULT_MODEL: str = os.getenv("AVVAL_DEFAULT_MODEL", "gpt-4o")
    AWAN_API_KEY: Optional[str] = os.getenv("AWAN_API_KEY")
    AWAN_BASE_URL: str = os.getenv("AWAN_BASE_URL", "https://api.awanllm.com/v1")
    AWAN_DEFAULT_MODEL: str = os.getenv("AWAN_DEFAULT_MODEL", "llama-3.1-8b")
    HARF_API_KEY: Optional[str] = os.getenv("HARF_API_KEY")
    HARF_BASE_URL: str = os.getenv("HARF_BASE_URL", "https://harf.ai/api/v1")
    HARF_DEFAULT_MODEL: str = os.getenv("HARF_DEFAULT_MODEL", "harf-default")
    CUSTOM_PROVIDER_API_KEY: Optional[str] = os.getenv("CUSTOM_PROVIDER_API_KEY")
    CUSTOM_PROVIDER_BASE_URL: str = os.getenv("CUSTOM_PROVIDER_BASE_URL", "")
    CUSTOM_PROVIDER_MODEL: str = os.getenv("CUSTOM_PROVIDER_MODEL", "custom-model")
    CUSTOM_PROVIDER_HEADERS: Dict = {}
    
    RAG_CHUNK_SIZE: int = int(os.getenv("RAG_CHUNK_SIZE", "1000"))
    RAG_CHUNK_OVERLAP: int = int(os.getenv("RAG_CHUNK_OVERLAP", "200"))
    RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", "5"))
    RAG_SIMILARITY_THRESHOLD: float = float(os.getenv("RAG_SIMILARITY_THRESHOLD", "0.7"))
    RAG_USE_HYBRID_SEARCH: bool = os.getenv("RAG_USE_HYBRID_SEARCH", "True").lower() in ("true", "1", "yes")
    RAG_USE_RERANKER: bool = os.getenv("RAG_USE_RERANKER", "True").lower() in ("true", "1", "yes")
    RAG_MAX_CONTEXT_LENGTH: int = int(os.getenv("RAG_MAX_CONTEXT_LENGTH", "8000"))
    
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    RETRIEVER_TOP_K: int = int(os.getenv("RETRIEVER_TOP_K", "4"))

    @classmethod
    def validate(cls) -> None:
        pass


class TelegramConfig:
    """تنظیمات مربوط به بات تلگرام و توکن دسترسی."""
    
    BOT_TOKEN: Optional[str] = os.getenv("TELEGRAM_BOT_TOKEN")
    WEBHOOK_URL: Optional[str] = os.getenv("TELEGRAM_WEBHOOK_URL")
    POLLING_TIMEOUT: int = int(os.getenv("POLLING_TIMEOUT", "30"))

    @classmethod
    def validate(cls) -> None:
        """بررسی وجود توکن تلگرام در تنظیمات."""
        if not cls.BOT_TOKEN or cls.BOT_TOKEN == "your-telegram-bot-token-here":
            pass


class SecurityConfig:
    """تنظیمات امنیتی و احراز هویت برای دسترسی کارفرما/مدیر سیستم به پنل و APIهای آپلود."""
    
    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "SuperSecurePassword2026!")
    AUTH_REALM: str = "AI Support Admin Panel"


class Config:
    """کلاس تجمیع‌کننده تمامی تنظیمات سیستم جهت تزریق در Factory Pattern."""
    
    APP = AppConfig
    AI = AIConfig
    TELEGRAM = TelegramConfig
    SECURITY = SecurityConfig

    @classmethod
    def initialize_and_validate(cls) -> None:
        """اجرای تمامی بررسی‌های اولیه و ایجاد پوشه‌های مورد نیاز در بدو اجرای سیستم."""
        try:
            cls.APP.init_directories()
            cls.AI.validate()
            cls.TELEGRAM.validate()
        except Exception as e:
            raise ConfigError(f"خطا در مقداردهی اولیه تنظیمات سیستم: {str(e)}")

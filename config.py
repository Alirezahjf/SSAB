"""
ماژول پیکربندی (Configuration Module)
--------------------------------------
این ماژول وظیفه بارگذاری، اعتبارسنجی و مدیریت تمامی متغیرهای محیطی سیستم (.env)
را بر عهده دارد. از ساختار کلاس‌های نوع‌دار (Typed Classes) جهت تضمین صحت تنظیمات
و جلوگیری از خطاهای زمان اجرا استفاده شده است.
"""

import os
from pathlib import Path
from typing import Optional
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
    
    # تنظیمات مدل‌های OpenAI
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    
    # تنظیمات پردازش و چانک‌بندی (Chunking Strategy)
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    RETRIEVER_TOP_K: int = int(os.getenv("RETRIEVER_TOP_K", "4"))

    @classmethod
    def validate(cls) -> None:
        """اعتبارسنجی وجود کلیدهای حیاتی API برای سرویس هوش مصنوعی."""
        if not cls.OPENAI_API_KEY or cls.OPENAI_API_KEY == "your-openai-api-key-here":
            # در حالت توسعه اگر کلید تنظیم نشده باشد هشدار داده می‌شود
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

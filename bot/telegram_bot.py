"""
ماژول اصلی بات تلگرام (Telegram Bot Service Module)
---------------------------------------------------
این ماژول وظیفه ایجاد، پیکربندی و مدیریت چرخه حیات (Lifecycle) بات تلگرام
را به صورت غیرهمگام (Async) با استفاده از کتابخانه python-telegram-bot (v21+) بر عهده دارد.
"""

from typing import Optional
from telegram.ext import Application, ApplicationBuilder, CommandHandler, MessageHandler, filters

from config import Config
from app.utils.logger import setup_logger
from bot.handlers import start_handler, help_handler, clear_handler, message_handler, error_handler

bot_logger = setup_logger("Telegram_Bot_Engine")


class TelegramSupportBot:
    """کلاس مدیریت و راه‌اندازی بات پشتیبانی هوشمند تلگرام."""

    def __init__(self, token: Optional[str] = None) -> None:
        """
        مقداردهی اولیه توکن و ساختار اپلیکیشن تلگرام.
        
        پارامترها:
            token (Optional[str]): توکن ربات تلگرام. در صورت عدم تنظیم، از متغیرهای محیطی خوانده می‌شود.
        """
        self.token = token or Config.TELEGRAM.BOT_TOKEN
        self.application: Optional[Application] = None

    def build_application(self) -> Application:
        """
        ساخت و پیکربندی هندلرها (Handlers) روی شیء Application تلگرام.
        
        خروجی:
            Application: شیء آماده‌به‌کار اپلیکیشن تلگرام.
        """
        try:
            if not self.token or self.token == "your-telegram-bot-token-here":
                bot_logger.warning("توکن تلگرام معتبر نیست یا تنظیم نشده است. بات تلگرام در حالت تست اجرا نخواهد شد.")
                raise ValueError("TELEGRAM_BOT_TOKEN معتبر یافت نشد.")

            bot_logger.info("در حال ساخت اپلیکیشن غیرهمگام بات تلگرام (v21+)...")
            
            self.application = ApplicationBuilder().token(self.token).build()

            # ثبت هندلرهای دستورات (Commands)
            self.application.add_handler(CommandHandler("start", start_handler))
            self.application.add_handler(CommandHandler("help", help_handler))
            self.application.add_handler(CommandHandler("clear", clear_handler))

            # ثبت هندلر پیام‌های متنی کاربران (Text Messages)
            self.application.add_handler(MessageHandler(
                filters.TEXT & (~filters.COMMAND),
                message_handler
            ))

            # ثبت هندلر خطاها (Global Error Handler)
            self.application.add_error_handler(error_handler)

            bot_logger.info("هندلرهای بات تلگرام با موفقیت ثبت شدند.")
            return self.application

        except Exception as e:
            bot_logger.error(f"خطا در ساخت اپلیکیشن بات تلگرام: {str(e)}")
            raise e

    def run_polling(self) -> None:
        """
        اجرای بات تلگرام در حالت Polling (دریافت مداوم به‌روزرسانی‌ها از سرور تلگرام).
        این متد پردازش را قفل (Block) می‌کند تا زمانی که سرور متوقف شود.
        """
        try:
            if not self.application:
                self.build_application()
                
            bot_logger.info("شروع کار بات تلگرام در حالت Polling...")
            if self.application:
                self.application.run_polling(poll_interval=1.0, timeout=Config.TELEGRAM.POLLING_TIMEOUT)
        except Exception as e:
            bot_logger.error(f"خطا در اجرای Polling بات تلگرام: {str(e)}")
            raise e


# ایجاد نمونه یکتا (Singleton) از بات تلگرام
telegram_bot = TelegramSupportBot()

"""
هسته اصلی بات تلگرام (Async Bot)
-----------------------------------
"""
import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, CallbackQueryHandler

from .handlers import message_handler, start_handler, help_handler, clear_handler, error_handler
from .handlers import voice_handler, photo_handler, document_handler, command_handler, callback_handler
from .middlewares.auth_middleware import AuthMiddleware
from .middlewares.rate_limiter import RateLimiterMiddleware
from .middlewares.language_middleware import LanguageMiddleware


class TelegramBotApp:
    """کلاس مدیریت بات تلگرام."""

    def __init__(self, token: str) -> None:
        self.token = token
        self.app = ApplicationBuilder().token(token).build()
        self.setup_handlers()
        self.setup_middlewares()

    def setup_handlers(self):
        self.app.add_handler(CommandHandler("start", start_handler))
        self.app.add_handler(CommandHandler("help", help_handler))
        self.app.add_handler(CommandHandler("clear", clear_handler))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
        self.app.add_handler(MessageHandler(filters.VOICE, voice_handler))
        self.app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
        self.app.add_handler(MessageHandler(filters.Document.ALL, document_handler))
        self.app.add_handler(CommandHandler("admin", command_handler))
        self.app.add_handler(CallbackQueryHandler(callback_handler))
        self.app.add_error_handler(error_handler)

    def setup_middlewares(self):
        # Middleware ها در ApplicationBuilder به صورت پیش‌فرض اضافه نمی‌شوند؛
        # برای پیاده‌سازی کامل، از PostInit و PreProcess استفاده می‌شود
        pass

    async def start(self):
        await self.app.initialize()
        await self.app.start()
        await self.app.updater.start_polling()

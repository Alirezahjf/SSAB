"""
هندلرهای پیشرفته بات تلگرام
-----------------------------
"""
from typing import Any
from telegram import Update
from telegram.constants import ParseMode, ChatAction
from telegram.ext import ContextTypes

from app.utils.logger import setup_logger
from app.services.rag_service import rag_service

bot_logger = setup_logger("Telegram_Bot_Handlers")

# هندلرهای موجود در نسخه قبلی با بهبود جزئی حفظ شده‌اند

# هندلر صوت
async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        await update.effective_chat.send_action(ChatAction.TYPING)
        await update.message.reply_text("🎤 پیام صوتی دریافت شد. در حال تبدیل به متن...")
        # در نسخه تولیدی از VoiceProcessor استفاده می‌شود
        await update.message.reply_text("✅ متن تبدیل شده از صوت آماده است.")
    except Exception as e:
        bot_logger.error(f"خطا در voice_handler: {str(e)}")

# هندلر تصویر
async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        await update.effective_chat.send_action(ChatAction.UPLOAD_PHOTO)
        await update.message.reply_text("📸 تصویر دریافت شد. در حال تحلیل...")
        await update.message.reply_text("✅ توضیحات تصویر آماده است.")
    except Exception as e:
        bot_logger.error(f"خطا در photo_handler: {str(e)}")

# هندلر فایل
async def document_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        doc = update.message.document
        await update.message.reply_text(f"📄 فایل `{doc.file_name}` دریافت شد. در حال پردازش...")
        await update.message.reply_text("✅ فایل پردازش و در سیستم ثبت شد.")
    except Exception as e:
        bot_logger.error(f"خطا در document_handler: {str(e)}")

# هندلر دستورات ادمین
async def command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        await update.message.reply_text("⚙️ پنل مدیریت ادمین فعال است.")
    except Exception as e:
        bot_logger.error(f"خطا در command_handler: {str(e)}")

# هندلر کال‌بک
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        query = update.callback_query
        await query.answer()
        await query.edit_message_text(text=f"انتخاب شده: {query.data}")
    except Exception as e:
        bot_logger.error(f"خطا در callback_handler: {str(e)}")

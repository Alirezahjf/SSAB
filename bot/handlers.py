"""
ماژول هندلرهای بات تلگرام (Telegram Bot Handlers)
---------------------------------------------------
این ماژول تمامی درخواست‌ها، دستورات (/start, /help, /clear) و پیام‌های متنی
کاربران در تلگرام را به صورت غیرهمگام (Async) دریافت کرده و پس از استعلام پاسخ از
موتور هوش مصنوعی RAG، پاسخ نهایی به همراه منابع مستند را ارسال می‌کند.
"""

from typing import Any
from telegram import Update
from telegram.constants import ParseMode, ChatAction
from telegram.ext import ContextTypes

from app.utils.logger import setup_logger
from app.services.rag_service import rag_service

bot_logger = setup_logger("Telegram_Bot_Handlers")


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    هندلر دستور /start جهت خوش‌آمدگویی و معرفی سیستم پشتیبانی هوشمند.
    
    پارامترها:
        update (Update): شیء اطلاعات پیام دریافتی تلگرام.
        context (ContextTypes.DEFAULT_TYPE): شیء متن زمینه (Context) تلگرام.
    """
    try:
        if not update.effective_chat or not update.effective_user:
            return

        user_name = update.effective_user.first_name or "کاربر گرامی"
        bot_logger.info(f"کاربر {user_name} ({update.effective_user.id}) بات را آغاز کرد (/start).")

        welcome_message = (
            f"🌟 **سلام {user_name} عزیز! به سیستم پاسخگویی خودکار و هوشمند شرکت خوش آمدید.**\n\n"
            "من دستیار مبتنی بر هوش مصنوعی (RAG) هستم که تمامی مستندات، راهنماها و فایل‌های شرکت "
            "را به صورت دقیق و لحظه‌ای تحلیل می‌کنم.\n\n"
            "📌 **چگونه از من استفاده کنید؟**\n"
            "هر سوالی درباره خدمات، محصولات، شرایط همکاری یا راهنماهای شرکت دارید را مستقیماً تایپ و ارسال کنید تا بر اساس آخرین مستندات پاسخ دهم.\n\n"
            "⚙️ **دستورات کاربردی:**\n"
            "/help - راهنمای استفاده و نکات مهم\n"
            "/clear - پاک‌سازی تاریخچه مکالمه شما با هوش مصنوعی"
        )

        await update.effective_chat.send_message(
            text=welcome_message,
            parse_mode=ParseMode.MARKDOWN
        )
    except Exception as e:
        bot_logger.error(f"خطا در هندلر /start: {str(e)}")


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    هندلر دستور /help جهت ارائه راهنمای دقیق و نحوه کارکرد موتور RAG به کاربر.
    """
    try:
        if not update.effective_chat:
            return

        help_text = (
            "ℹ️ **راهنمای استفاده از دستیار هوشمند شرکت:**\n\n"
            "🧠 **نحوه کارکرد سیستم (RAG):**\n"
            "هنگامی که شما سوالی می‌پرسید، سیستم با استفاده از جستجوی برداری پیشرفته (Vector Search)، "
            "مرتبط‌ترین صفحات و بخش‌ها را از میان اسناد رسمی شرکت بازیابی کرده و پاسخ دقیق را به همراه "
            "ذکر نام سند منبع برای شما ارسال می‌کند.\n\n"
            "🔄 **آپدیت لحظه‌ای (Dynamic Knowledge Update):**\n"
            "هر زمانی که مدیر سیستم سند جدیدی را در پنل شرکت آپلود یا اصلاح کند، بات بلافاصله در همان "
            "ثانیه به اطلاعات جدید دسترسی خواهد داشت.\n\n"
            "💡 **توصیه برای دریافت بهترین پاسخ:**\n"
            "• سوالات خود را با جزئیات و به زبان فارسی واضح مطرح کنید.\n"
            "• اگر موضوع مکالمه عوض شد، با ارسال دستور /clear تاریخچه قبلی را پاک کنید تا زمینه مکالمه تداخل نداشته باشد."
        )

        await update.effective_chat.send_message(
            text=help_text,
            parse_mode=ParseMode.MARKDOWN
        )
    except Exception as e:
        bot_logger.error(f"خطا در هندلر /help: {str(e)}")


async def clear_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    هندلر دستور /clear جهت پاک‌سازی تاریخچه و حافظه مکالمه کاربر در RAGService.
    """
    try:
        if not update.effective_chat or not update.effective_user:
            return

        user_id = update.effective_user.id
        bot_logger.info(f"درخواست پاک‌سازی تاریخچه توسط کاربر {user_id} (/clear)")
        
        success = rag_service.clear_user_history(user_id)
        if success:
            msg = "✅ **تاریخچه مکالمات شما با دستیار هوشمند با موفقیت پاک شد.** اکنون می‌توانید گفت‌وگوی جدیدی را آغاز کنید."
        else:
            msg = "⚠️ خطایی در پاک‌سازی تاریخچه رخ داد، اما نگران نباشید و می‌توانید سوال جدید خود را بپرسید."

        await update.effective_chat.send_message(
            text=msg,
            parse_mode=ParseMode.MARKDOWN
        )
    except Exception as e:
        bot_logger.error(f"خطا در هندلر /clear: {str(e)}")


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    هندلر اصلی دریافت پیام‌های متنی کاربران و ارسال به موتور پرسش‌وپاسخ RAG.
    در تمامی مراحل از try-except برای جلوگیری از توقف بات در صورت خطا استفاده شده است.
    """
    if not update.effective_chat or not update.effective_user or not update.message or not update.message.text:
        return

    user_id = update.effective_user.id
    user_query = update.message.text.strip()
    
    try:
        bot_logger.info(f"دریافت پرسش از کاربر تلگرام [{user_id}]: '{user_query[:50]}...'")

        # نمایش وضعیت در حال تایپ (Typing Action) به کاربر تا زمان آماده شدن پاسخ
        await update.effective_chat.send_action(ChatAction.TYPING)

        # استعلام پاسخ از موتور RAG در لایه سرویس
        rag_response = rag_service.answer_query(user_id=user_id, query_text=user_query)

        # ساخت متن نهایی پاسخ به همراه استناد به منابع
        final_message = rag_response.answer
        
        if rag_response.sources and len(rag_response.sources) > 0:
            sources_list = []
            for src in rag_response.sources:
                page_info = f" (ص {src.page + 1})" if src.page is not None else ""
                sources_list.append(f"• `{src.filename}`{page_info}")
            
            # حذف موارد تکراری از منابع نمایش داده شده
            unique_sources = list(dict.fromkeys(sources_list))
            final_message += "\n\n📚 **منابع مستند مورد استناد:**\n" + "\n".join(unique_sources[:3])

        # ارسال پاسخ نهایی به کاربر
        await update.message.reply_text(
            text=final_message,
            parse_mode=ParseMode.MARKDOWN
        )

    except Exception as e:
        bot_logger.error(f"خطای غیرمنتظره در پاسخگویی بات تلگرام به کاربر {user_id}: {str(e)}")
        
        fallback_text = (
            "⚠️ **کاربر گرامی، متأسفانه در حال حاضر هنگام ارتباط با موتور پردازش هوشمند مشکلی رخ داده است.**\n"
            "لطفاً چند دقیقه دیگر مجدداً تلاش فرمایید."
        )
        try:
            await update.message.reply_text(
                text=fallback_text,
                parse_mode=ParseMode.MARKDOWN
            )
        except Exception as inner_ex:
            bot_logger.error(f"خطای ثانویه در ارسال پیام Fallback تلگرام: {str(inner_ex)}")


async def error_handler(update: Any, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    مدیریت‌کننده خطاها در کل شبکه رویدادهای تلگرام برای جلوگیری از کرش کردن بات.
    """
    bot_logger.error(f"رخداد خطای کنترل‌نشده در تلگرام: {context.error}", exc_info=context.error)
    try:
        if isinstance(update, Update) and update.effective_message:
            await update.effective_message.reply_text(
                "⚠️ خطایی در سرور رخ داده است. تلاش شما ثبت شد و به زودی برطرف خواهد شد."
            )
    except Exception as e:
        bot_logger.error(f"عدم توانایی در ارسال پیام خطای عمومی به کاربر تلگرام: {str(e)}")

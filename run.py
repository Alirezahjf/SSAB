"""
نقطه ورود اصلی سیستم (Entry Point Script)
------------------------------------------
این اسکریپت امکان اجرای هم‌زمان یا مجزای وب‌سرور Flask (پنل مدیریت و APIها)
و بات غیرهمگام تلگرام (Async Telegram Bot) را از طریق آرگومان‌های خط فرمان فراهم می‌سازد.

نحوه اجرا:
    python run.py --mode web    # فقط اجرای سرور Flask (پنل ادمین)
    python run.py --mode bot    # فقط اجرای بات تلگرام
    python run.py --mode both   # اجرای همزمان هر دو در ترد‌های جداگانه (پیش‌فرض)
"""

import argparse
import threading
import time
import sys
from typing import NoReturn

from config import Config
from app.utils.logger import system_logger
from app import create_app
from bot.telegram_bot import telegram_bot


def run_flask_server() -> None:
    """اجرای وب‌سرور Flask در محیط توسعه یا پروداکشن."""
    try:
        app = create_app()
        system_logger.info(f"🚀 وب‌سرور Flask در حال راه‌اندازی روی {Config.APP.HOST}:{Config.APP.PORT} ...")
        app.run(
            host=Config.APP.HOST,
            port=Config.APP.PORT,
            debug=Config.APP.DEBUG,
            use_reloader=False  # جلوگیری از اجرای دوگانه در حالت چند تردی
        )
    except Exception as e:
        system_logger.error(f"❌ خطا در اجرای وب‌سرور Flask: {str(e)}")


def run_telegram_service() -> None:
    """اجرای سرویس غیرهمگام بات تلگرام."""
    try:
        system_logger.info("🤖 در حال راه‌اندازی بات تلگرام...")
        telegram_bot.run_polling()
    except Exception as e:
        system_logger.error(f"❌ خطا در اجرای بات تلگرام: {str(e)}")


def main() -> None:
    """تابع اصلی مدیریت حالت‌های اجرایی سیستم بر اساس آرگومان‌های ورودی."""
    parser = argparse.ArgumentParser(
        description="سیستم هوشمند پاسخگویی خودکار با معماری RAG و بات تلگرام"
    )
    parser.add_argument(
        "--mode",
        choices=["web", "bot", "both"],
        default="both",
        help="انتخاب حالت اجرایی: web (فقط پنل ادمین)، bot (فقط بات تلگرام)، both (هر دو - پیش‌فرض)"
    )
    args = parser.parse_args()

    # انجام اعتبارسنجی‌ها و ایجاد ساختار پوشه‌ها در آغاز برنامه
    try:
        Config.initialize_and_validate()
    except Exception as e:
        system_logger.error(f"خطا در مقداردهی اولیه تنظیمات سیستم: {str(e)}")
        sys.exit(1)

    system_logger.info(f"=== آغاز به کار سیستم با حالت اجرایی: {args.mode.upper()} ===")

    if args.mode == "web":
        run_flask_server()
    elif args.mode == "bot":
        run_telegram_service()
    elif args.mode == "both":
        # اجرای Flask در یک ترد پس‌زمینه (Background Thread)
        flask_thread = threading.Thread(target=run_flask_server, daemon=True, name="FlaskServerThread")
        flask_thread.start()
        
        # وقفه کوتاه برای اطمینان از بالا آمدن سرور وب
        time.sleep(2)
        
        # اجرای بات تلگرام در ترد اصلی (به دلیل نیاز به Event Loop غیرهمگام)
        run_telegram_service()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        system_logger.info("🛑 دستور توقف دستی (KeyboardInterrupt) دریافت شد. سیستم با موفقیت خاموش شد.")
        sys.exit(0)
    except Exception as e:
        system_logger.error(f"❌ خطای غیرمنتظره در اجرای سیستم: {str(e)}")
        sys.exit(1)

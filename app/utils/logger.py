"""
ماژول لاگینگ (Logger Module)
----------------------------
این ماژول یک سیستم ثبت رویداد (Logging System) استاندارد، ساختاریافته و هم‌زمان
برای رصد مداوم وضعیت سیستم، رخدادهای RAG و خطاهای احتمالی در تمامی بخش‌ها فراهم می‌کند.
"""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(name: str = "AI_Support_System", log_file: Optional[Path] = None, level: int = logging.INFO) -> logging.Logger:
    """
    راه‌اندازی و بازگرداندن نمونه (Instance) لاگر با تنظیمات استاندارد.
    
    پارامترها:
        name (str): نام لاگر (معمولاً نام ماژول فراخوانی‌کننده).
        log_file (Optional[Path]): مسیر فایل ذخیره لاگ‌ها. در صورت عدم تنظیم، تنها در کنسول چاپ می‌شود.
        level (int): سطح لاگینگ (INFO, DEBUG, ERROR و ...).
        
    خروجی:
        logging.Logger: شیء پیکربندی‌شده جهت ثبت رخدادها.
    """
    try:
        logger = logging.getLogger(name)
        logger.setLevel(level)
        
        # جلوگیری از اضافه شدن چندباره هندلرهای تکراری در اجرای مجدد ماژول‌ها
        if logger.handlers:
            return logger
            
        # قالب‌بندی پیام‌های لاگ با تاریخ، زمان، سطح و نام ماژول
        formatter = logging.Formatter(
            fmt="%(asctime)s | [%(levelname)s] | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # هندلر خروجی استاندارد کنسول (Terminal / Console)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # هندلر فایل ذخیره‌سازی لاگ (در صورت مشخص بودن مسیر)
        if log_file:
            try:
                log_file.parent.mkdir(parents=True, exist_ok=True)
                file_handler = logging.FileHandler(log_file, encoding="utf-8")
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)
            except Exception as e:
                logger.warning(f"عدم توانایی در ایجاد فایل لاگ {log_file}: {str(e)}")
                
        return logger
    except Exception as e:
        # Fallback در صورت بروز خطا در تنظیمات لاگ
        basic_logger = logging.getLogger("fallback_logger")
        basic_logger.error(f"خطای بحرانی در تنظیم سیستم لاگینگ: {str(e)}")
        return basic_logger


# ایجاد لاگر اصلی پروژه برای استفاده عمومی
system_logger = setup_logger("SSAB_System")

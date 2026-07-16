"""
ماژول امنیت و احراز هویت (Security Module)
-------------------------------------------
این ماژول شامل ابزارهای امنیتی از جمله احراز هویت اولیه (HTTP Basic Authentication)
برای پنل مدیریت Flask، بررسی امنیت فایل‌های آپلودی و محاسبه هش اسناد جهت جلوگیری
از ایندکسینگ تکراری است.
"""

import hashlib
from functools import wraps
from pathlib import Path
from typing import Callable, Any, Tuple
from flask import request, Response, jsonify
from werkzeug.utils import secure_filename

from config import Config
from app.utils.logger import system_logger


def check_auth(username: str, password: str) -> bool:
    """
    بررسی صحت نام کاربری و رمز عبور وارد شده توسط مدیر سیستم.
    
    پارامترها:
        username (str): نام کاربری دریافتی از درخواست.
        password (str): رمز عبور دریافتی از درخواست.
        
    خروجی:
        bool: مقدار True در صورت تطابق با تنظیمات و False در غیر این صورت.
    """
    try:
        return (
            username == Config.SECURITY.ADMIN_USERNAME and
            password == Config.SECURITY.ADMIN_PASSWORD
        )
    except Exception as e:
        system_logger.error(f"خطا در هنگام بررسی احراز هویت: {str(e)}")
        return False


def authenticate() -> Response:
    """
    ارسال پاسخ 401 Unauthorized به همراه سرآیند جهت درخواست احراز هویت از مرورگر یا کلاینت.
    
    خروجی:
        Response: شیء پاسخ Flask با وضعیت 401.
    """
    return Response(
        "برای دسترسی به این بخش نیاز به ورود و احراز هویت است.\n"
        "لطفاً نام کاربری و رمز عبور معتبر وارد کنید.",
        401,
        {"WWW-Authenticate": f'Basic realm="{Config.SECURITY.AUTH_REALM}"'}
    )


def login_required(f: Callable[..., Any]) -> Callable[..., Any]:
    """
    دکوریتور احراز هویت (Basic Auth Decorator) برای محافظت از روت‌های حساس و پنل مدیریت.
    
    پارامترها:
        f (Callable): تابع روت Flask که باید محافظت شود.
        
    خروجی:
        Callable: تابع پوششی (Wrapper) که احراز هویت را بررسی می‌کند.
    """
    @wraps(f)
    def decorated(*args: Any, **kwargs: Any) -> Any:
        try:
            auth = request.authorization
            if not auth or not check_auth(auth.username, auth.password):
                system_logger.warning(f"تلاش ناموفق برای دسترسی غیرمجاز از IP: {request.remote_addr}")
                return authenticate()
            return f(*args, **kwargs)
        except Exception as e:
            system_logger.error(f"خطای غیرمنتظره در بررسی دکوریتور ورود: {str(e)}")
            return jsonify({"error": "خطای داخلی سرور در فرآیند احراز هویت"}), 500
            
    return decorated


def allowed_file(filename: str) -> bool:
    """
    بررسی معتبر بودن پسوند فایل آپلود شده.
    
    پارامترها:
        filename (str): نام فایل آپلودی.
        
    خروجی:
        bool: مقدار True اگر پسوند فایل مجاز باشد (pdf, txt).
    """
    try:
        return "." in filename and \
            filename.rsplit(".", 1)[1].lower() in Config.APP.ALLOWED_EXTENSIONS
    except Exception as e:
        system_logger.error(f"خطا در اعتبارسنجی نام فایل {filename}: {str(e)}")
        return False


def get_secure_filepath(filename: str) -> Path:
    """
    ایجاد مسیر امن و تمیز برای ذخیره‌سازی فایل درون پوشه آپلود.
    
    پارامترها:
        filename (str): نام اولیه فایل.
        
    خروجی:
        Path: مسیر کامل و امن جهت ذخیره فایل.
    """
    clean_name = secure_filename(filename)
    return Config.APP.UPLOAD_FOLDER / clean_name


def calculate_file_hash(filepath: Path) -> str:
    """
    محاسبه هش SHA256 محتوای فایل جهت اعتبارسنجی یکتایی و جلوگیری از تکرار ایندکس.
    
    پارامترها:
        filepath (Path): مسیر فایل مورد نظر.
        
    خروجی:
        str: رشته هش هگزادسیمال SHA256.
    """
    try:
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            # خواندن چانک‌های ۴ کیلوبایتی برای بهینه‌سازی مصرف حافظه RAM
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        system_logger.error(f"خطا در محاسبه هش فایل {filepath}: {str(e)}")
        raise e

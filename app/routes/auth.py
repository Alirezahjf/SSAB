"""
ماژول کنترلر احراز هویت (Auth Blueprint)
----------------------------------------
این ماژول نقاط دسترسی (Endpoints) مربوط به وضعیت ورود مدیر سیستم را مدیریت می‌کند.
"""

from flask import Blueprint, jsonify, request
from app.utils.security import login_required, authenticate
from app.utils.logger import system_logger

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/status", methods=["GET"])
@login_required
def check_login_status():
    """بررسی وضعیت ورود و احراز هویت کارفرما/مدیر در سیستم."""
    try:
        return jsonify({
            "status": "authenticated",
            "message": "شما با موفقیت به عنوان مدیر سیستم احراز هویت شده‌اید.",
            "user": request.authorization.username
        }), 200
    except Exception as e:
        system_logger.error(f"خطا در بررسی وضعیت ورود: {str(e)}")
        return jsonify({"error": "خطای سرور در تایید هویت"}), 500


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    """خروج از حساب کاربری از طریق ارسال درخواست احراز هویت مجدد به مرورگر."""
    system_logger.info(f"درخواست خروج از سیستم از IP: {request.remote_addr}")
    return authenticate()

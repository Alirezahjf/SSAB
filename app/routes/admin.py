"""
ماژول مدیریت اسناد و پنل ادمین (Admin Blueprint)
------------------------------------------------
این ماژول کنترلرهای اصلی پنل کارفرما را فراهم می‌سازد. از جمله:
۱. آپلود امن اسناد PDF و TXT و ایندکسینگ لحظه‌ای (Dynamic Knowledge Update)
۲. مشاهده وضعیت اسناد موجود در پایگاه‌داده برداری
۳. حذف اسناد و به‌روزرسانی آنی حافظه سیستم
۴. تست زنده پرسش‌وپاسخ RAG از طریق رابط وب
"""

from pathlib import Path
from flask import Blueprint, request, jsonify, render_template
from werkzeug.utils import secure_filename

from app.utils.security import login_required, allowed_file, get_secure_filepath
from app.utils.logger import system_logger
from app.services.ingestion_service import ingestion_service
from app.services.vector_db import vector_db_service
from app.services.rag_service import rag_service

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin", methods=["GET"])
@login_required
def admin_dashboard():
    """نمایش صفحه وب پنل مدیریت (Admin Dashboard) برای آپلود و رصد اسناد."""
    try:
        documents = vector_db_service.get_all_documents_metadata()
        return render_template("admin_dashboard.html", documents=documents)
    except Exception as e:
        system_logger.error(f"خطا در بارگذاری صفحه داشبورد مدیریت: {str(e)}")
        return render_template("admin_dashboard.html", documents=[], error=str(e))


@admin_bp.route("/api/admin/upload", methods=["POST"])
@login_required
def upload_document():
    """
    دریافت فایل از کارفرما، ذخیره‌سازی امن و اجرای پایپ‌لاین ایندکسینگ.
    با اجرای این متد، پایگاه‌دانش به صورت لحظه‌ای آپدیت می‌شود.
    """
    try:
        if "file" not in request.files:
            return jsonify({"error": "هیچ فایلی در درخواست ارسال نشده است."}), 400
            
        file = request.files["file"]
        if file.filename == "" or not file.filename:
            return jsonify({"error": "نام فایل انتخابی معتبر نیست."}), 400
            
        if not allowed_file(file.filename):
            return jsonify({
                "error": "پسوند فایل غیرمجاز است. تنها فایل‌های PDF و TXT پشتیبانی می‌شوند."
            }), 400

        # ایجاد مسیر امن و ذخیره موقت فایل روی سرور
        filepath: Path = get_secure_filepath(file.filename)
        file.save(filepath)
        system_logger.info(f"فایل {file.filename} با موفقیت در مسیر {filepath} ذخیره شد.")

        # اجرای سرویس پردازش و افزودن به ChromaDB
        success, metadata, message = ingestion_service.process_and_index_file(filepath)

        if success:
            return jsonify({
                "status": "success",
                "message": message,
                "metadata": metadata.model_dump()
            }), 201
        else:
            return jsonify({
                "status": "error",
                "message": message,
                "metadata": metadata.model_dump()
            }), 500

    except Exception as e:
        system_logger.error(f"خطای غیرمنتظره در آپلود و پردازش فایل: {str(e)}")
        return jsonify({"error": f"خطای داخلی سرور در آپلود فایل: {str(e)}"}), 500


@admin_bp.route("/api/admin/documents", methods=["GET"])
@login_required
def list_documents():
    """بازگرداندن لیست تمامی اسناد موجود در پایگاه‌داده برداری به صورت JSON."""
    try:
        docs = vector_db_service.get_all_documents_metadata()
        return jsonify({"status": "success", "count": len(docs), "documents": docs}), 200
    except Exception as e:
        system_logger.error(f"خطا در استخراج لیست اسناد: {str(e)}")
        return jsonify({"error": f"خطا در دریافت لیست اسناد: {str(e)}"}), 500


@admin_bp.route("/api/admin/documents/<filename>", methods=["DELETE"])
@login_required
def delete_document_route(filename: str):
    """
    حذف یک سند از پایگاه‌داده برداری و سیستم فایل.
    پس از حذف، بات تلگرام دیگر به آن سند دسترسی نخواهد داشت (Dynamic Knowledge Update).
    """
    try:
        clean_filename = secure_filename(filename)
        success, message = ingestion_service.delete_document(clean_filename)
        
        if success:
            return jsonify({"status": "success", "message": message}), 200
        else:
            return jsonify({"status": "not_found", "message": message}), 404
    except Exception as e:
        system_logger.error(f"خطا در حذف سند {filename} از روت وب: {str(e)}")
        return jsonify({"error": f"خطای سرور در حذف سند: {str(e)}"}), 500


@admin_bp.route("/api/admin/query", methods=["POST"])
@login_required
def test_query_route():
    """تست زنده موتور RAG از طریق پنل ادمین وب (بدون نیاز به تلگرام)."""
    try:
        data = request.get_json()
        if not data or "query" not in data:
            return jsonify({"error": "متن پرسش (query) در بدنه درخواست الزامی است."}), 400
            
        query_text = data["query"]
        user_id = data.get("user_id", 999999)  # شناسه فرضی برای تست ادمین
        
        response = rag_service.answer_query(user_id, query_text)
        return jsonify(response.model_dump()), 200
    except Exception as e:
        system_logger.error(f"خطا در تست پرسش RAG در پنل ادمین: {str(e)}")
        return jsonify({"error": f"خطای پردازش پرسش: {str(e)}"}), 500

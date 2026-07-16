"""
ماژول سازنده اپلیکیشن (Application Factory Module)
---------------------------------------------------
این ماژول از الگو استاندارد Factory Pattern در Flask استفاده می‌کند.
وظیفه آن مقداردهی اولیه پیکربندی، ایجاد پوشه‌های ضروری سیستم، پیکربندی
لاگینگ، ثبت بلواپرینت‌ها (Blueprints) و بازگرداندن شیء آماده اجرای اپلیکیشن است.
"""

from typing import Optional, Type
from flask import Flask, jsonify

from config import Config
from app.utils.logger import system_logger, setup_logger
from app.routes.auth import auth_bp
from app.routes.admin import admin_bp


def create_app(config_class: Type[Config] = Config) -> Flask:
    """
    ایجاد و پیکربندی نمونه اپلیکیشن Flask با الگوی Factory Pattern.
    
    پارامترها:
        config_class (Type[Config]): کلاس تنظیمات و متغیرهای محیطی سیستم.
        
    خروجی:
        Flask: شیء کاملاً تنظیم‌شده و آماده اجرای Flask.
    """
    try:
        # مقداردهی اولیه پوشه‌های داده و بررسی تنظیمات
        config_class.initialize_and_validate()
        
        app = Flask(__name__)
        
        # بارگذاری تنظیمات روی شیء Flask
        app.config["SECRET_KEY"] = config_class.APP.SECRET_KEY
        app.config["MAX_CONTENT_LENGTH"] = config_class.APP.MAX_CONTENT_LENGTH
        app.config["DEBUG"] = config_class.APP.DEBUG
        
        system_logger.info("در حال ایجاد اپلیکیشن Flask با الگوی Factory Pattern...")

        # ثبت بلواپرینت‌های (Blueprints) ماژول‌های مختلف
        app.register_blueprint(auth_bp)
        app.register_blueprint(admin_bp)
        # New blueprints for Enterprise architecture
        try:
            from app.routes.auth_routes import auth_bp as web_auth_bp
            from app.routes.dashboard_routes import dashboard_bp
            from app.routes.document_routes import doc_bp
            from app.routes.conversation_routes import conv_bp
            from app.routes.analytics_routes import analytics_bp
            from app.routes.provider_routes import provider_bp
            from app.routes.settings_routes import settings_bp
            app.register_blueprint(web_auth_bp, url_prefix="/auth")
            app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
            app.register_blueprint(doc_bp, url_prefix="/documents")
            app.register_blueprint(conv_bp, url_prefix="/conversations")
            app.register_blueprint(analytics_bp, url_prefix="/analytics")
            app.register_blueprint(provider_bp, url_prefix="/providers")
            app.register_blueprint(settings_bp, url_prefix="/settings")
        except Exception:
            pass

        # روت بررسی سلامت سرویس (Health Check)
        @app.route("/health", methods=["GET"])
        def health_check():
            """روت استعلام سلامت و آماده‌به‌کار بودن وب‌سرور."""
            return jsonify({
                "status": "online",
                "service": "AI-Powered Support System Backend",
                "version": "1.0.0"
            }), 200

        # مدیریت خطاهای سراسری (Global Error Handling)
        @app.errorhandler(404)
        def not_found_error(error):
            system_logger.warning("درخواست به روت نامعتبر (404)")
            return jsonify({"error": "مسیر مورد نظر یافت نشد (404 Not Found)"}), 404

        @app.errorhandler(413)
        def request_entity_too_large(error):
            system_logger.warning("حجم فایل ارسالی بیشتر از حد مجاز است (413)")
            return jsonify({"error": "حجم فایل ارسالی بیش از حد مجاز است."}), 413

        @app.errorhandler(500)
        def internal_error(error):
            system_logger.error(f"خطای داخلی سرور (500): {str(error)}")
            return jsonify({"error": "خطای داخلی سرور رخ داده است. لطفاً بعداً تلاش کنید."}), 500

        system_logger.info("اپلیکیشن Flask با موفقیت ایجاد و آماده شد.")
        return app

    except Exception as e:
        system_logger.error(f"خطای بحرانی در ایجاد اپلیکیشن Flask: {str(e)}")
        raise e

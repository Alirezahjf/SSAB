"""
ماژول پردازش و ایندکسینگ اسناد (Ingestion Service)
--------------------------------------------------
این ماژول وظیفه خواندن فایل‌های آپلودی (PDF و TXT)، استخراج متن، چانک‌بندی دقیق
(Chunking Strategy) با استفاده از RecursiveCharacterTextSplitter و ارسال چانک‌ها
به پایگاه‌داده برداری جهت به‌روزرسانی لحظه‌ای (Dynamic Knowledge Update) را بر عهده دارد.
"""

from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Tuple
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader

from config import Config
from app.utils.logger import system_logger
from app.utils.security import calculate_file_hash
from app.services.vector_db import vector_db_service
from app.models.document import DocumentMetadata


class IngestionService:
    """سرویس مدیریت پایپ‌لاین ورود و پردازش اسناد (Ingestion Pipeline)."""

    def __init__(self) -> None:
        """آماده‌سازی استراتژی چانک‌بندی (Chunking Strategy) بر اساس تنظیمات سیستم."""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=Config.AI.CHUNK_SIZE,
            chunk_overlap=Config.AI.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ".", "!", "?", "،", " ", ""]
        )

    def process_and_index_file(self, filepath: Path) -> Tuple[bool, DocumentMetadata, str]:
        """
        پردازش کامل یک فایل از مرحله بارگذاری تا چانک‌بندی و ذخیره در وکتور استور.
        
        پارامترها:
            filepath (Path): مسیر فایل ذخیره‌شده روی سرور.
            
        خروجی:
            Tuple[bool, DocumentMetadata, str]: وضعیت موفقیت، متادیتای سند و پیام نتیجه.
        """
        filename = filepath.name
        file_extension = filepath.suffix.lower().lstrip(".")
        
        try:
            system_logger.info(f"شروع پردازش فایل جدید: {filename} (نوع: {file_extension})")
            
            # محاسبه هش فایل جهت بررسی یکتایی یا ذخیره در متادیتا
            file_hash = calculate_file_hash(filepath)
            
            # بارگذاری محتویات متنی فایل بر اساس نوع پسوند
            raw_docs: List[Document] = []
            if file_extension == "pdf":
                loader = PyPDFLoader(str(filepath))
                raw_docs = loader.load()
            elif file_extension == "txt":
                loader = TextLoader(str(filepath), encoding="utf-8")
                raw_docs = loader.load()
            else:
                msg = f"فرمت فایل {file_extension} پشتیبانی نمی‌شود."
                system_logger.error(msg)
                return False, DocumentMetadata(filename=filename, file_type=file_extension, file_hash="", status="ERROR"), msg

            if not raw_docs:
                msg = f"هیچ محتوای متنی قابل استخراجی در فایل {filename} یافت نشد."
                system_logger.warning(msg)
                return False, DocumentMetadata(filename=filename, file_type=file_extension, file_hash=file_hash, status="ERROR"), msg

            # چانک‌بندی اسناد با استفاده از RecursiveCharacterTextSplitter
            system_logger.info(f"در حال چانک‌بندی محتوای فایل {filename}...")
            chunked_docs = self.text_splitter.split_documents(raw_docs)
            
            # غنی‌سازی متادیتای هر چانک قبل از ارسال به ChromaDB
            upload_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for idx, doc in enumerate(chunked_docs):
                doc.metadata.update({
                    "filename": filename,
                    "file_type": file_extension,
                    "file_hash": file_hash,
                    "chunk_index": idx,
                    "upload_date": upload_timestamp,
                    "source": filename
                })

            # حذف چانک‌های قدیمی همین فایل در صورت وجود (Dynamic Knowledge Update)
            system_logger.info(f"حذف نسخه‌های قدیمی احتمالی از فایل {filename} در پایگاه‌داده...")
            vector_db_service.delete_by_filename(filename)

            # افزودن چانک‌های جدید به وکتور استور
            system_logger.info(f"افزودن {len(chunked_docs)} چانک جدید به ChromaDB...")
            vector_db_service.add_documents(chunked_docs)

            metadata = DocumentMetadata(
                filename=filename,
                file_type=file_extension,
                file_hash=file_hash,
                chunk_count=len(chunked_docs),
                upload_date=upload_timestamp,
                status="INDEXED"
            )

            msg = f"فایل {filename} با موفقیت در قالب {len(chunked_docs)} چانک پردازش و ایندکس شد."
            system_logger.info(msg)
            return True, metadata, msg

        except Exception as e:
            error_msg = f"خطا در پردازش و ایندکس فایل {filename}: {str(e)}"
            system_logger.error(error_msg)
            error_meta = DocumentMetadata(
                filename=filename,
                file_type=file_extension,
                file_hash="",
                chunk_count=0,
                status="ERROR"
            )
            return False, error_meta, error_msg

    def delete_document(self, filename: str) -> Tuple[bool, str]:
        """
        حذف کامل یک سند و تمامی چانک‌های مرتبط با آن از سیستم و پایگاه‌داده.
        
        پارامترها:
            filename (str): نام فایل جهت حذف.
            
        خروجی:
            Tuple[bool, str]: وضعیت موفقیت و پیام نتیجه.
        """
        try:
            system_logger.info(f"درخواست حذف سند {filename} از کل سیستم...")
            success = vector_db_service.delete_by_filename(filename)
            
            # بررسی و حذف فایل فیزیکی از دیسک در صورت وجود
            file_path = Config.APP.UPLOAD_FOLDER / filename
            if file_path.exists():
                try:
                    file_path.unlink()
                    system_logger.info(f"فایل فیزیکی {filename} از سرور حذف شد.")
                except Exception as ex:
                    system_logger.warning(f"عدم توانایی در حذف فایل فیزیکی {filename}: {str(ex)}")

            if success:
                return True, f"سند {filename} و تمامی چانک‌های آن با موفقیت حذف شدند."
            else:
                return False, f"سند {filename} در پایگاه‌داده یافت نشد یا قبلاً حذف شده است."
        except Exception as e:
            msg = f"خطا در عملیات حذف سند {filename}: {str(e)}"
            system_logger.error(msg)
            return False, msg


# ساخت نمونه یکتا برای استفاده در کنترلرهای Flask
ingestion_service = IngestionService()

"""
ماژول مدیریت پایگاه‌داده برداری (Vector DB Service)
---------------------------------------------------
این ماژول ارتباط با پایگاه‌داده برداری ChromaDB را مدیریت می‌کند. از الگوی
Singleton جهت حفظ یک اتصال پایدار به حافظه دیسکی (Persistent Storage) استفاده
شده و تمامی عملیات افزودن، حذف، جستجو و پاکسازی اسناد برداری از طریق این کلاس انجام می‌شود.
"""

from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import chromadb
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

from config import Config
from app.utils.logger import system_logger


class VectorDBService:
    """کلاس سرویس مدیریت پایگاه‌داده برداری ChromaDB."""
    
    _instance: Optional["VectorDBService"] = None
    
    def __new__(cls) -> "VectorDBService":
        """پیاده‌سازی الگوی Singleton جهت جلوگیری از ایجاد چندباره کلاینت ChromaDB."""
        if cls._instance is None:
            cls._instance = super(VectorDBService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        """آماده‌سازی مدل‌های امبدینگ و اتصال به ذخیره‌ساز ChromaDB."""
        if getattr(self, "_initialized", False):
            return
            
        try:
            system_logger.info("در حال راه‌اندازی سرویس پایگاه‌داده برداری ChromaDB...")
            
            # آماده‌سازی مدل امبدینگ OpenAI
            self.embeddings = OpenAIEmbeddings(
                model=Config.AI.EMBEDDING_MODEL,
                openai_api_key=Config.AI.OPENAI_API_KEY,
                openai_api_base=Config.AI.OPENAI_BASE_URL if Config.AI.OPENAI_BASE_URL != "https://api.openai.com/v1" else None
            )
            
            # اتصال به ذخیره‌ساز پایدار ChromaDB در مسیر مشخص‌شده
            self.collection_name = "ai_support_knowledge_base"
            self.vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=str(Config.APP.CHROMA_PERSIST_DIRECTORY)
            )
            
            self._initialized = True
            system_logger.info("سرویس ChromaDB با موفقیت راه‌اندازی و متصل شد.")
        except Exception as e:
            system_logger.error(f"خطا در راه‌اندازی سرویس پایگاه‌داده برداری ChromaDB: {str(e)}")
            raise e

    def add_documents(self, documents: List[Document]) -> List[str]:
        """
        افزودن چانک‌های متنی (Documents) به پایگاه‌داده برداری ChromaDB.
        این عملیات به صورت خودکار و لحظه‌ای (Dynamic Update) ایندکس را به‌روز می‌کند.
        
        پارامترها:
            documents (List[Document]): لیست اسناد چانک‌شده آماده برای ایندکس.
            
        خروجی:
            List[str]: لیست شناسه‌های یکتا (UUID / IDs) تخصیص‌یافته به چانک‌ها.
        """
        try:
            if not documents:
                system_logger.warning("لیست اسناد ورودی برای افزودن به ChromaDB خالی است.")
                return []
                
            system_logger.info(f"در حال افزودن {len(documents)} تکه متنی به پایگاه‌داده برداری...")
            ids = self.vector_store.add_documents(documents)
            system_logger.info(f"تعداد {len(ids)} تکه با موفقیت به ChromaDB اضافه و ذخیره شد.")
            return ids
        except Exception as e:
            system_logger.error(f"خطا در افزودن اسناد به ChromaDB: {str(e)}")
            raise e

    def delete_by_filename(self, filename: str) -> bool:
        """
        حذف تمامی چانک‌های مربوط به یک فایل خاص از ChromaDB بر اساس متادیتای filename.
        این قابلیت امکان آپدیت داینامیک و حذف فایل‌های قدیمی را فراهم می‌کند.
        
        پارامترها:
            filename (str): نام فایل جهت حذف از وکتور استور.
            
        خروجی:
            bool: مقدار True در صورت موفقیت در عملیات حذف.
        """
        try:
            system_logger.info(f"درخواست حذف چانک‌های مربوط به فایل: {filename}")
            # دریافت داده‌ها از مجموعه بر اساس متادیتا جهت استخراج شناسه‌ها
            collection = self.vector_store._collection
            results = collection.get(where={"filename": filename})
            
            ids_to_delete = results.get("ids", [])
            if not ids_to_delete:
                system_logger.warning(f"هیچ چانکی با نام فایل {filename} در پایگاه‌داده یافت نشد.")
                return False
                
            collection.delete(ids=ids_to_delete)
            system_logger.info(f"تعداد {len(ids_to_delete)} چانک مربوط به فایل {filename} با موفقیت حذف شد.")
            return True
        except Exception as e:
            system_logger.error(f"خطا در حذف اسناد فایل {filename} از ChromaDB: {str(e)}")
            raise e

    def similarity_search_with_score(self, query: str, k: int = 4) -> List[Tuple[Document, float]]:
        """
        جستجوی شباهت برداری همراه با نمره شباهت (Similarity Score).
        
        پارامترها:
            query (str): متن پرسش کاربر.
            k (int): تعداد نتایج برتر درخواستی.
            
        خروجی:
            List[Tuple[Document, float]]: لیست زوج‌های سند و نمره شباهت.
        """
        try:
            results = self.vector_store.similarity_search_with_relevance_scores(query, k=k)
            return results
        except Exception as e:
            # در صورتی که تابع relevance score با مدل خاصی خطا دهد، از جستجوی استاندارد استفاده می‌شود
            system_logger.warning(f"جستجو با نمره شباهت با خطا مواجه شد، استفاده از جستجوی پایه: {str(e)}")
            try:
                docs = self.vector_store.similarity_search(query, k=k)
                return [(doc, 1.0) for doc in docs]
            except Exception as inner_e:
                system_logger.error(f"خطا در جستجوی شباهت پایگاه‌داده برداری: {str(inner_e)}")
                return []

    def get_all_documents_metadata(self) -> List[Dict[str, Any]]:
        """
        استخراج لیست تمامی اسناد موجود در پایگاه‌داده همراه با تعداد چانک‌های هر فایل.
        
        خروجی:
            List[Dict[str, Any]]: خلاصه اطلاعات اسناد جهت نمایش در پنل مدیریت.
        """
        try:
            collection = self.vector_store._collection
            data = collection.get(include=["metadatas"])
            metadatas = data.get("metadatas", [])
            
            summary_dict: Dict[str, Dict[str, Any]] = {}
            for meta in metadatas:
                if not meta or "filename" not in meta:
                    continue
                fname = meta["filename"]
                if fname not in summary_dict:
                    summary_dict[fname] = {
                        "filename": fname,
                        "file_type": meta.get("file_type", "unknown"),
                        "upload_date": meta.get("upload_date", "نامشخص"),
                        "chunk_count": 0
                    }
                summary_dict[fname]["chunk_count"] += 1
                
            return list(summary_dict.values())
        except Exception as e:
            system_logger.error(f"خطا در دریافت لیست متادیتای اسناد از ChromaDB: {str(e)}")
            return []

    def get_retriever(self, top_k: int = 4) -> Any:
        """
        بازگرداندن شیء بازیابی (Retriever) استاندارد LangChain جهت استفاده در زنجیره‌ها.
        
        پارامترها:
            top_k (int): تعداد اسناد بازیابی شده در هر درخواست.
            
        خروجی:
            Any: شیء VectorStoreRetriever.
        """
        return self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": top_k}
        )


# ایجاد نمونه یکتا (Singleton Instance) برای دسترسی در سراسر سیستم
vector_db_service = VectorDBService()

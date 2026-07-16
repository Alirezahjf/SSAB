"""
ماژول مدل‌های داده اسناد و پاسخگویی (Document & RAG Models)
------------------------------------------------------------
این ماژول ساختار داده‌های ورودی و خروجی سیستم از جمله اطلاعات متادیتای اسناد،
چانک‌های ایندکس شده، درخواست‌های کاربر و نتایج خروجی RAG را به کمک Pydantic
تعریف و اعتبارسنجی می‌کند.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    """مدل متادیتای سند ذخیره‌شده در سیستم و پایگاه‌داده برداری."""
    
    filename: str = Field(..., description="نام اصلی سند آپلود شده")
    file_type: str = Field(..., description="نوع فایل (مثلاً pdf یا txt)")
    file_hash: str = Field(..., description="هش SHA256 جهت جلوگیری از تکرار")
    chunk_count: int = Field(default=0, description="تعداد تکه‌ها (Chunks) تولید شده از سند")
    upload_date: str = Field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        description="تاریخ و زمان آپلود سند به وقت سیستم"
    )
    status: str = Field(default="INDEXED", description="وضعیت جاری سند در پایگاه‌داده (INDEXED / ERROR / PROCESSING)")


class DocumentChunk(BaseModel):
    """مدل نمایشی یک تکه (Chunk) متنی در پایگاه‌داده برداری ChromaDB."""
    
    chunk_id: str = Field(..., description="شناسه یکتای تکه متنی در ChromaDB")
    content: str = Field(..., description="محتوای متنی تکه (Text Chunk)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="متادیتای الحاقی شامل صفحه و نام فایل")


class RAGQueryRequest(BaseModel):
    """مدل درخواست پرسش از سیستم RAG."""
    
    user_id: int = Field(..., description="شناسه کاربر پرسش‌کننده (مثلاً Telegram User ID)")
    query: str = Field(..., min_length=1, description="متن پرسش کاربر از سیستم پشتیبانی")
    chat_history: Optional[List[Dict[str, str]]] = Field(
        default_factory=list,
        description="تاریخچه مکالمات قبلی کاربر جهت حفظ زمینه (Context / Memory)"
    )


class RAGSourceDocument(BaseModel):
    """مدل اطلاعات منبع (Citation Source) استخراج‌شده برای پاسخگویی."""
    
    filename: str = Field(..., description="نام فایل منبع")
    page: Optional[int] = Field(default=None, description="شماره صفحه سند در صورت وجود")
    content_snippet: str = Field(..., description="برشی از متن مرتبط استخراج شده")
    score: Optional[float] = Field(default=None, description="امتیاز شباهت برداری (Similarity Score)")


class RAGQueryResponse(BaseModel):
    """مدل پاسخ نهایی سیستم RAG به پرسش کاربر."""
    
    answer: str = Field(..., description="پاسخ هوشمند تولید شده توسط مدل زبانی (LLM)")
    sources: List[RAGSourceDocument] = Field(
        default_factory=list,
        description="لیست منابع مستند استفاده شده برای تولید پاسخ"
    )
    execution_time_ms: float = Field(default=0.0, description="مدت زمان پردازش و پاسخگویی بر حسب میلی‌ثانیه")
    success: bool = Field(default=True, description="نشان‌دهنده موفقیت‌آمیز بودن فرآیند پاسخگویی")
    error_message: Optional[str] = Field(default=None, description="پیام خطا در صورت بروز مشکل")

"""
ماژول موتور پرسش‌وپاسخ (RAG Engine Service)
--------------------------------------------
این ماژول هسته اصلی هوش مصنوعی پاسخگو است. با بازیابی اسناد مرتبط از ChromaDB،
ترکیب با تاریخچه مکالمات و اعمال پرامپت مهندسی‌شده دقیق (Prompt Engineering)،
پاسخ‌های حرفه‌ای، مستند و مبتنی بر واقعیت (Grounded) به کاربران تلگرام ارائه می‌دهد.
"""

import time
from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser

from config import Config
from app.utils.logger import system_logger
from app.services.vector_db import vector_db_service
from app.models.document import RAGQueryResponse, RAGSourceDocument


# پرامپت مهندسی‌شده اختصاصی برای دستیار پشتیبانی سازمانی
SYSTEM_PROMPT_TEMPLATE = """شما دستیار هوشمند، مودب و حرفه‌ای پشتیبانی مشتریان شرکت هستید.
شما فقط و فقط بر اساس متون و اسناد زیر (Context) به سوال کاربر پاسخ می‌دهید.

اصول و دستورالعمل‌های بسیار مهم پاسخگویی:
۱. پاسخ شما باید دقیق، شفاف، ساختاریافته و کاملاً بر اساس اطلاعات موجود در بخش «اسناد بازیابی‌شده» باشد.
۲. اگر اطلاعات کافی برای پاسخگویی به سوال کاربر در اسناد بازیابی‌شده وجود ندارد، با احترام و صراحت بگویید: «متأسفانه در حال حاضر اطلاعات مستندی در اسناد شرکت برای پاسخ به این سوال یافت نشد. لطفاً با تیم پشتیبانی انسانی تماس بگیرید.» به هیچ عنوان از خودتان اطلاعات ساختگی (Hallucination) تولید نکنید.
۳. در پاسخگویی، لحنی کاملاً رسمی، محترمانه و در عین حال صمیمی و راهگشا داشته باشید.
۴. اگر سوال کاربر ادامه مکالمه قبلی است، به تاریخچه مکالمه توجه کنید و پاسخی منسجم ارائه دهید.

--- اسناد بازیابی‌شده از پایگاه‌دانش شرکت ---
{context}
-----------------------------------------------
"""


class RAGService:
    """سرویس مدیریت زنجیره پرسش‌وپاسخ هوشمند (RAG Chain) و مدیریت حافظه."""

    def __init__(self) -> None:
        """آماده‌سازی مدل زبانی (LLM) و ساختار پرامپت سیستم."""
        try:
            self.llm = ChatOpenAI(
                model=Config.AI.LLM_MODEL,
                temperature=Config.AI.LLM_TEMPERATURE,
                openai_api_key=Config.AI.OPENAI_API_KEY,
                openai_api_base=Config.AI.OPENAI_BASE_URL if Config.AI.OPENAI_BASE_URL != "https://api.openai.com/v1" else None
            )
            
            self.prompt = ChatPromptTemplate.from_messages([
                ("system", SYSTEM_PROMPT_TEMPLATE),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{question}")
            ])
            
            # حافظه مکالمات درون‌حافظه‌ای برای کاربران (User ID -> List of Messages)
            self.user_sessions: Dict[int, List[Any]] = {}
            self.output_parser = StrOutputParser()
        except Exception as e:
            system_logger.error(f"خطا در راه‌اندازی اولیه RAGService: {str(e)}")

    def _get_user_history(self, user_id: int, max_turns: int = 5) -> List[Any]:
        """
        دریافت تاریخچه مکالمات کاربر جهت حفظ زمینه در گفت‌وگو.
        
        پارامترها:
            user_id (int): شناسه یکتای کاربر.
            max_turns (int): حداکثر تعداد رفت‌وبرگشت‌های مکالمه نگهداری‌شده.
            
        خروجی:
            List[Any]: لیست پیام‌های LangChain (HumanMessage / AIMessage).
        """
        history = self.user_sessions.get(user_id, [])
        return history[-max_turns * 2:]

    def _update_user_history(self, user_id: int, question: str, answer: str) -> None:
        """
        به‌روزرسانی تاریخچه مکالمات کاربر پس از هر پاسخگویی موفق.
        
        پارامترها:
            user_id (int): شناسه کاربر.
            question (str): پرسش کاربر.
            answer (str): پاسخ تولیدی سیستم.
        """
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = []
        self.user_sessions[user_id].append(HumanMessage(content=question))
        self.user_sessions[user_id].append(AIMessage(content=answer))

    def clear_user_history(self, user_id: int) -> bool:
        """
        پاک‌سازی کامل تاریخچه گفت‌وگوی یک کاربر خاص.
        
        پارامترها:
            user_id (int): شناسه کاربر.
            
        خروجی:
            bool: وضعیت موفقیت عملیات.
        """
        try:
            if user_id in self.user_sessions:
                del self.user_sessions[user_id]
                system_logger.info(f"تاریخچه مکالمه کاربر {user_id} پاک‌سازی شد.")
            return True
        except Exception as e:
            system_logger.error(f"خطا در پاک‌سازی تاریخچه کاربر {user_id}: {str(e)}")
            return False

    def answer_query(self, user_id: int, query_text: str) -> RAGQueryResponse:
        """
        اجرای کامل فرآیند RAG: بازیابی اسناد مرتبط، ساخت پرامپت، فراخوانی LLM و بازگرداندن پاسخ.
        به دلیل اتصال مستقیم به vector_db_service، تمامی آپدیت‌های اسناد (Dynamic Knowledge Update)
        به‌صورت خودکار در این بازیابی اعمال می‌شوند.
        
        پارامترها:
            user_id (int): شناسه کاربر.
            query_text (str): متن سوال کاربر.
            
        خروجی:
            RAGQueryResponse: پاسخ نهایی حاوی متن، منابع مستند و زمان پردازش.
        """
        start_time = time.time()
        system_logger.info(f"دریافت پرسش جدید از کاربر {user_id}: '{query_text}'")
        
        try:
            # مرحله ۱: بازیابی اسناد مرتبط (Semantic Similarity Search)
            top_k = Config.AI.RETRIEVER_TOP_K
            docs_with_scores = vector_db_service.similarity_search_with_score(query_text, k=top_k)
            
            # قالب‌بندی متون استخراجی جهت تزریق در پرامپت
            context_pieces: List[str] = []
            source_docs: List[RAGSourceDocument] = []
            
            for doc, score in docs_with_scores:
                filename = doc.metadata.get("filename", "سند نامشخص")
                page = doc.metadata.get("page", None)
                snippet = doc.page_content.strip()
                
                # آماده‌سازی ساختار متن منبع برای مدل
                page_info = f" (صفحه {page + 1})" if isinstance(page, int) else ""
                context_pieces.append(f"منبع: [{filename}{page_info}]\nمتن: {snippet}")
                
                # اضافه کردن به لیست منابع نهایی پاسخ
                source_docs.append(
                    RAGSourceDocument(
                        filename=filename,
                        page=page,
                        content_snippet=snippet[:200] + ("..." if len(snippet) > 200 else ""),
                        score=round(float(score), 4) if score is not None else None
                    )
                )

            # اگر هیچ سندی یافت نشد
            if not context_pieces:
                system_logger.warning(f"هیچ سند مرتبطی برای پرسش '{query_text}' یافت نشد.")
                context_str = "هیچ سندی در پایگاه دانش مرتبط با این پرسش یافت نشد."
            else:
                context_str = "\n\n".join(context_pieces)

            # مرحله ۲: استخراج تاریخچه مکالمات
            chat_history = self._get_user_history(user_id)

            # مرحله ۳: ساخت زنجیره و اجرای استنتاج مدل زبانی (LLM Inference)
            chain = self.prompt | self.llm | self.output_parser
            
            system_logger.info(f"ارسال پرامپت به مدل {Config.AI.LLM_MODEL} جهت تولید پاسخ...")
            answer = chain.invoke({
                "context": context_str,
                "chat_history": chat_history,
                "question": query_text
            })

            # مرحله ۴: به‌روزرسانی حافظه مکالمات کاربر
            self._update_user_history(user_id, query_text, answer)

            exec_time = (time.time() - start_time) * 1000.0
            system_logger.info(f"پاسخ‌دهی به کاربر {user_id} در {exec_time:.2f} میلی‌ثانیه با موفقیت انجام شد.")

            return RAGQueryResponse(
                answer=answer,
                sources=source_docs,
                execution_time_ms=exec_time,
                success=True,
                error_message=None
            )

        except Exception as e:
            exec_time = (time.time() - start_time) * 1000.0
            error_msg = f"خطای سیستمی در پردازش پرسش RAG: {str(e)}"
            system_logger.error(error_msg)
            
            # بازگرداندن پاسخ Fallback جهت جلوگیری از توقف و کرش کردن بات تلگرام
            fallback_answer = (
                "متأسفانه در حال حاضر هنگام پردازش پاسخ شما خطایی در سیستم رخ داده است. "
                "لطفاً دقایقی دیگر مجدداً تلاش فرمایید یا با پشتیبانی فنی تماس بگیرید."
            )
            return RAGQueryResponse(
                answer=fallback_answer,
                sources=[],
                execution_time_ms=exec_time,
                success=False,
                error_message=str(e)
            )


# ساخت نمونه یکتا (Singleton) از موتور RAG
rag_service = RAGService()

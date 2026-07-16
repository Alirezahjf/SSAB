"""Cross-Encoder Re-ranker"""
from typing import List
from langchain_core.documents import Document

class CrossEncoderReranker:
    async def rerank(self, query: str, docs: List[Document], top_k: int = 5) -> List[Document]:
        # پیاده‌سازی ساده: مرتب‌سازی بر اساس امتیاز موجود در متادیتا یا بازگشت همان اسناد
        return docs[:top_k]

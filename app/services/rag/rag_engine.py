"""
موتور اصلی RAG (Retrieval-Augmented Generation)
-----------------------------------------------
این ماژول هسته RAG را با ترکیب Hybrid Search، Re-ranking و Context Building پیاده‌سازی می‌کند.
"""
import time
from typing import List, Optional, Dict, Any

from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

from app.utils.logger import system_logger
from config import Config
from app.services.vector_db import vector_db_service
from .retriever import HybridRetriever
from .reranker import CrossEncoderReranker
from .query_expander import HyDEQueryExpander
from .context_builder import ContextBuilder
from .answer_validator import AnswerValidator
from .citation_extractor import CitationExtractor


class RAGEngine:
    """موتور پیشرفته RAG با Hybrid Search و Self-RAG."""

    def __init__(self) -> None:
        self.retriever = HybridRetriever(vector_db_service)
        self.reranker = CrossEncoderReranker()
        self.query_expander = HyDEQueryExpander()
        self.context_builder = ContextBuilder()
        self.validator = AnswerValidator()
        self.citation_extractor = CitationExtractor()

    async def retrieve_and_generate(
        self,
        query: str,
        user_id: int,
        provider: Any,
        top_k: int = 5,
        use_reranker: bool = True,
    ) -> Dict[str, Any]:
        start = time.time()
        # ۱. گسترش پرسش (HyDE)
        expanded_query = await self.query_expander.expand(query)
        # ۲. بازیابی ترکیبی (Hybrid)
        docs = await self.retriever.retrieve(expanded_query, k=top_k * 2)
        # ۳. رتبه‌بندی مجدد (Re-ranking)
        if use_reranker and docs:
            docs = await self.reranker.rerank(query, docs, top_k=top_k)
        else:
            docs = docs[:top_k]
        # ۴. ساخت Context
        context = self.context_builder.build(docs)
        # ۵. تولید پاسخ (توسط Provider)
        result = await provider.generate(query, context=context)
        # ۶. اعتبارسنجی پاسخ و استخراج استناد
        citations = self.citation_extractor.extract(result.content, docs)
        validated = await self.validator.validate(query, result.content, docs, citations)
        exec_time = (time.time() - start) * 1000.0
        return {
            "answer": validated.get("validated_answer", result.content),
            "sources": docs,
            "citations": citations,
            "execution_time_ms": exec_time,
            "success": True,
            "expanded_query": expanded_query,
        }

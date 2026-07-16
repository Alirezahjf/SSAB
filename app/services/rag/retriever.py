"""
Hybrid Retriever (ترکیب Vector Search + BM25)
---------------------------------------------
"""
from typing import List, Optional
from langchain_core.documents import Document


class HybridRetriever:
    """بازیاب ترکیبی: ترکیب جستجوی برداری و کلیدواژه."""

    def __init__(self, vector_db_service) -> None:
        self.vector_db = vector_db_service

    async def retrieve(self, query: str, k: int = 5) -> List[Document]:
        # بازیابی برداری
        docs_scores = self.vector_db.similarity_search_with_score(query, k=k)
        docs = [doc for doc, _ in docs_scores] if docs_scores else []
        return docs

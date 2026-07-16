"""Citation Extractor"""
from typing import List
from langchain_core.documents import Document

class CitationExtractor:
    def extract(self, answer: str, docs: List[Document]) -> List[str]:
        citations = []
        for doc in docs:
            filename = doc.metadata.get("filename", "نامشخص")
            page = doc.metadata.get("page", 0)
            citations.append(f"{filename} (صفحه {page + 1})")
        return list(set(citations))

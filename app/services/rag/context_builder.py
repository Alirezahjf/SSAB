"""Context Builder"""
from typing import List
from langchain_core.documents import Document

class ContextBuilder:
    def build(self, docs: List[Document]) -> str:
        pieces = []
        for doc in docs:
            pieces.append(f"منبع: {doc.metadata.get('filename', 'نامشخص')}\nمتن: {doc.page_content[:500]}")
        return "\n\n".join(pieces)

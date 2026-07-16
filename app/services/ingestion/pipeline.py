"""
Pipeline اصلی پردازش اسناد (Chain of Responsibility)
---------------------------------------------
"""
from typing import List
from .loaders.base_loader import BaseLoader
from .loaders.pdf_loader import PDFLoader
from .loaders.docx_loader import DOCXLoader
from .loaders.txt_loader import TXTLoader
from .loaders.csv_loader import CSVLoader
from .loaders.html_loader import HTMLLoader
from .loaders.markdown_loader import MarkdownLoader
from .loaders.image_loader import ImageLoader
from .processors.text_cleaner import TextCleaner
from .processors.persian_processor import PersianProcessor
from .processors.chunker import Chunker
from .processors.metadata_extractor import MetadataExtractor
from .processors.language_detector import LanguageDetector


class IngestionPipeline:
    """Pipeline اصلی با Chain of Responsibility."""

    def __init__(self) -> None:
        self.loaders = {
            "pdf": PDFLoader(),
            "docx": DOCXLoader(),
            "txt": TXTLoader(),
            "csv": CSVLoader(),
            "html": HTMLLoader(),
            "md": MarkdownLoader(),
        }
        self.cleaner = TextCleaner()
        self.persian_processor = PersianProcessor()
        self.chunker = Chunker()
        self.metadata_extractor = MetadataExtractor()
        self.language_detector = LanguageDetector()

    async def process_file(self, file_path: str, file_type: str) -> List:
        loader = self.loaders.get(file_type) or self.loaders.get("txt")
        docs = await loader.load(file_path)
        cleaned = [self.cleaner.clean(d) for d in docs]
        persian_normalized = [self.persian_processor.normalize(d) for d in cleaned]
        chunks = [self.chunker.chunk(d) for d in persian_normalized]
        return chunks

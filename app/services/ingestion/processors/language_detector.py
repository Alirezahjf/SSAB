"""Language Detector"""
from langdetect import detect

class LanguageDetector:
    def detect(self, text: str) -> str:
        try:
            return detect(text)
        except Exception:
            return "unknown"

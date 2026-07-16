"""Intent Detector"""
class IntentDetector:
    def detect(self, text: str) -> str:
        if "سوال" in text or "چیست" in text:
            return "question"
        if "شکایت" in text or "مشکل" in text:
            return "complaint"
        return "general"

"""Image Analyzer (Vision)"""
class ImageAnalyzer:
    async def analyze(self, image_path: str, prompt: str = "توصیف تصویر") -> str:
        return f"[توضیحات تصویر برای: {prompt}]"

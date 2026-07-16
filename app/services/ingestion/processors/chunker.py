"""Smart Chunker"""
class Chunker:
    def chunk(self, text: str, size: int = 1000, overlap: int = 200) -> list:
        return [text[i:i+size] for i in range(0, len(text), size - overlap)]

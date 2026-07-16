"""Metadata Extractor"""
class MetadataExtractor:
    def extract(self, file_path: str, doc: str) -> dict:
        return {"file_path": file_path, "length": len(doc)}

"""Persian NLP Processor با hazm"""
import hazm

class PersianProcessor:
    def __init__(self):
        self.normalizer = hazm.Normalizer()
        self.lemmatizer = hazm.Lemmatizer()

    def normalize(self, text: str) -> str:
        return self.normalizer.normalize(text)

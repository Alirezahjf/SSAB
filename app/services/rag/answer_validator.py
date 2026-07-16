"""Answer Validator"""

class AnswerValidator:
    async def validate(self, query: str, answer: str, docs: list, citations: list) -> dict:
        return {"validated_answer": answer, "validated_citations": citations, "confidence": 0.9}

"""
Provider برای Ollama (مدل‌های محلی - Llama 3.1, Mistral)
------------------------------------------------------
"""
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.messages import HumanMessage, SystemMessage

from .base_provider import BaseAIProvider, GenerationResult, ConnectionStatus


class OllamaProvider(BaseAIProvider):
    """Provider برای مدل‌های محلی Ollama."""

    def __init__(
        self,
        api_key: str = "",
        base_url: Optional[str] = "http://localhost:11434",
        model_name: str = "llama3.1",
        max_tokens: int = 2048,
        temperature: float = 0.7,
        timeout: int = 60,
        max_retries: int = 3,
        retry_delay: float = 2.0,
        custom_headers: Optional[dict] = None,
        proxy: Optional[str] = None,
        fallback_provider_name: Optional[str] = None,
    ) -> None:
        super().__init__(
            api_key=api_key, base_url=base_url, model_name=model_name,
            max_tokens=max_tokens, temperature=temperature, timeout=timeout,
            max_retries=max_retries, retry_delay=retry_delay,
            custom_headers=custom_headers, proxy=proxy,
            fallback_provider_name=fallback_provider_name,
        )
        self.chat_model = ChatOllama(
            model=self.model_name,
            base_url=self.base_url,
            temperature=self.temperature,
        )
        self.embed_model = OllamaEmbeddings(
            model=self.model_name,
            base_url=self.base_url,
        )

    async def generate(self, prompt: str, context: Optional[str] = None,
                       history: Optional[list] = None, **kwargs) -> GenerationResult:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            messages = [
                SystemMessage(content="شما یک دستیار هوشمند حرفه‌ای هستید."),
            ]
            if context:
                messages.append(SystemMessage(content=f"Context:\n{context}"))
            messages.append(HumanMessage(content=prompt))
            response = await self.chat_model.ainvoke(messages)
            content = response.content if hasattr(response, "content") else str(response)
            return GenerationResult(content=content, model=self.model_name, provider_name=self.provider_name)
        except Exception as e:
            raise RuntimeError(f"Ollama error: {e}") from e

    async def stream_generate(self, prompt: str, context: Optional[str] = None,
                              history: Optional[list] = None, **kwargs) -> AsyncGenerator[str, None]:
        messages = [SystemMessage(content="شما یک دستیار هوشمند حرفه‌ای هستید.")]
        if context:
            messages.append(SystemMessage(content=f"Context:\n{context}"))
        messages.append(HumanMessage(content=prompt))
        try:
            async for chunk in self.chat_model.astream(messages):
                yield chunk.content if hasattr(chunk, "content") else str(chunk)
        except Exception as e:
            yield f"[خطا: {str(e)}]"

    async def get_embeddings(self, texts: list) -> list:
        return await self.embed_model.aembed_documents(texts)

    async def validate_connection(self) -> ConnectionStatus:
        import time
        start = time.time()
        try:
            await self.generate("سلام", max_tokens=5)
            return ConnectionStatus(is_connected=True, latency_ms=(time.time() - start) * 1000)
        except Exception as e:
            return ConnectionStatus(is_connected=False, error_message=str(e))

    async def analyze_image(self, image_data, prompt="توصیف تصویر") -> str:
        return "[Ollama مستقیماً Vision ندارد]"

    async def transcribe_audio(self, audio_data) -> str:
        return "[Ollama مستقیماً Whisper ندارد]"

    def supports_vision(self) -> bool:
        return False
    def supports_audio(self) -> bool:
        return False
    def supports_persian(self) -> bool:
        return True

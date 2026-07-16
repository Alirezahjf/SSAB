"""
Provider سفارشی برای هر endpoint سازگار با OpenAI API Format
------------------------------------------------------------
این Provider به کاربر اجازه می‌دهد هر endpoint دلخواه (مثلاً سرویس‌های داخلی)
را با ارائه base_url و model_name سفارشی به سیستم متصل کند.
"""
from typing import Optional, Dict, List, Any, AsyncGenerator

from openai import AsyncOpenAI
from .base_provider import BaseAIProvider, GenerationResult, ConnectionStatus


class CustomProvider(BaseAIProvider):
    """Provider سفارشی با endpoint قابل تنظیم."""

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = "",
        model_name: str = "custom-model",
        max_tokens: int = 4096,
        temperature: float = 0.7,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        custom_headers: Optional[Dict] = None,
        proxy: Optional[str] = None,
        fallback_provider_name: Optional[str] = None,
    ) -> None:
        super().__init__(
            api_key=api_key, base_url=base_url or "https://api.openai.com/v1",
            model_name=model_name, max_tokens=max_tokens, temperature=temperature,
            timeout=timeout, max_retries=max_retries, retry_delay=retry_delay,
            custom_headers=custom_headers, proxy=proxy,
            fallback_provider_name=fallback_provider_name,
        )
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=self.base_url,
            timeout=timeout,
            max_retries=max_retries,
            default_headers=custom_headers or {},
        )

    async def generate(self, prompt: str, context: Optional[str] = None,
                       history: Optional[list] = None, **kwargs) -> GenerationResult:
        messages = [{"role": "system", "content": "شما یک دستیار حرفه‌ای هستید."}]
        if context:
            messages.append({"role": "system", "content": f"Context:\n{context}"})
        messages.append({"role": "user", "content": prompt})
        resp = await self.client.chat.completions.create(
            model=self.model_name, messages=messages,
            max_tokens=kwargs.get("max_tokens", self.max_tokens),
            temperature=kwargs.get("temperature", self.temperature),
        )
        content = resp.choices[0].message.content or ""
        return GenerationResult(
            content=content, model=self.model_name,
            usage_tokens=resp.usage.total_tokens if resp.usage else None,
            provider_name=self.provider_name,
        )

    async def stream_generate(self, prompt: str, context: Optional[str] = None,
                              history: Optional[list] = None, **kwargs) -> AsyncGenerator[str, None]:
        messages = [{"role": "system", "content": "شما یک دستیار حرفه‌ای هستید."}]
        if context:
            messages.append({"role": "system", "content": f"Context:\n{context}"})
        messages.append({"role": "user", "content": prompt})
        stream = await self.client.chat.completions.create(
            model=self.model_name, messages=messages,
            max_tokens=kwargs.get("max_tokens", self.max_tokens),
            temperature=kwargs.get("temperature", self.temperature), stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content if chunk.choices else None
            if delta:
                yield delta

    async def get_embeddings(self, texts: list) -> list:
        resp = await self.client.embeddings.create(
            model=kwargs.get("embedding_model", "text-embedding-3-small"), input=texts,
        )
        return [item.embedding for item in resp.data]

    async def validate_connection(self) -> ConnectionStatus:
        import time
        start = time.time()
        try:
            await self.generate("سلام", max_tokens=5)
            return ConnectionStatus(is_connected=True, latency_ms=(time.time() - start) * 1000)
        except Exception as e:
            return ConnectionStatus(is_connected=False, error_message=str(e))

    async def analyze_image(self, image_data, prompt="توصیف") -> str:
        return "[Custom Provider Vision به endpoint بستگی دارد]"

    async def transcribe_audio(self, audio_data) -> str:
        return "[Custom Provider Audio به endpoint بستگی دارد]"

    def supports_vision(self) -> bool:
        return False
    def supports_audio(self) -> bool:
        return False
    def supports_persian(self) -> bool:
        return False

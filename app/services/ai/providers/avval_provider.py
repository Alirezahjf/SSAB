"""
[ایرانی] Provider برای AvalAI / اول AI (avval.ai)
---------------------------------------------------
مستندات API در: https://docs.avalai.ir/en/api-reference/introduction
- Endpoint: https://api.avalai.ir/v1/chat/completions
- فرمت کاملاً سازگار با OpenAI
- Auth: Bearer API_KEY
- مدل‌ها: gpt-4o, gpt-4, claude-3-5-sonnet و ...
"""
from typing import Optional, Dict, List, Any, AsyncGenerator
from openai import AsyncOpenAI
from .base_provider import BaseAIProvider, GenerationResult, ConnectionStatus


class AvvalProvider(BaseAIProvider):
    """Provider ایرانی AvalAI (اول AI)."""

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = "https://api.avalai.ir/v1",
        model_name: str = "gpt-4o",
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
            api_key=api_key, base_url=base_url, model_name=model_name,
            max_tokens=max_tokens, temperature=temperature, timeout=timeout,
            max_retries=max_retries, retry_delay=retry_delay,
            custom_headers=custom_headers, proxy=proxy,
            fallback_provider_name=fallback_provider_name,
        )
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            default_headers=custom_headers or {},
        )

    async def generate(self, prompt: str, context: Optional[str] = None,
                       history: Optional[list] = None, **kwargs) -> GenerationResult:
        messages = [{"role": "system", "content": "شما یک دستیار هوشمند حرفه‌ای هستید."}]
        if context:
            messages.append({"role": "system", "content": f"اسناد مرتبط:\n{context}"})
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
        from .openai_provider import OpenAIProvider
        return await OpenAIProvider(api_key=self.api_key).get_embeddings(texts)

    async def validate_connection(self) -> ConnectionStatus:
        import time
        start = time.time()
        try:
            await self.generate("سلام", max_tokens=5)
            return ConnectionStatus(is_connected=True, latency_ms=(time.time() - start) * 1000,
                                    available_models=["gpt-4o", "gpt-4", "claude-3-5-sonnet", "gemini-1.5-pro"])
        except Exception as e:
            return ConnectionStatus(is_connected=False, error_message=str(e))

    async def analyze_image(self, image_data, prompt="توصیف تصویر") -> str:
        return "[AvalAI مستقیماً Vision ندارد]"

    async def transcribe_audio(self, audio_data) -> str:
        return "[AvalAI مستقیماً Whisper ندارد]"

    def supports_vision(self) -> bool:
        return False
    def supports_audio(self) -> bool:
        return False
    def supports_persian(self) -> bool:
        return True

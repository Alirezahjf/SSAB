"""
Provider برای Anthropic (Claude 3.5 Sonnet, Claude 3 Opus)
------------------------------------------------------
"""
import time
import asyncio
from typing import List, Optional, Any, AsyncGenerator, Dict

import anthropic
from anthropic import AsyncAnthropic, APIError, RateLimitError

from .base_provider import BaseAIProvider, GenerationResult, ConnectionStatus, ModelInfo


class AnthropicProvider(BaseAIProvider):
    """Provider Anthropic Claude."""

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        model_name: str = "claude-3-5-sonnet-20241022",
        max_tokens: int = 4096,
        temperature: float = 0.7,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        custom_headers: Optional[Dict[str, str]] = None,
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
        self.client = AsyncAnthropic(
            api_key=api_key, base_url=base_url, timeout=timeout,
            max_retries=max_retries, default_headers=custom_headers,
        )

    async def generate(
        self, prompt: str, context: Optional[str] = None,
        history: Optional[List[Any]] = None, **kwargs: Any
    ) -> GenerationResult:
        messages = [{"role": "user", "content": prompt}]
        if context:
            messages.insert(0, {"role": "user", "content": f"Context:\n{context}"})
        if history:
            for msg in history[-10:]:
                if isinstance(msg, dict) and msg.get("role") in ("user", "assistant", "system"):
                    messages.insert(0, msg)
        system_text = kwargs.get("system", "شما یک دستیار هوشمند حرفه‌ای هستید.")
        try:
            resp = await self.client.messages.create(
                model=self.model_name,
                max_tokens=kwargs.get("max_tokens", self.max_tokens),
                temperature=kwargs.get("temperature", self.temperature),
                system=system_text,
                messages=messages,
            )
            content = resp.content[0].text if resp.content and hasattr(resp.content[0], "text") else str(resp.content)
            return GenerationResult(
                content=content, model=self.model_name,
                usage_tokens=resp.usage.input_tokens + resp.usage.output_tokens if resp.usage else None,
                finish_reason=resp.stop_reason,
                provider_name=self.provider_name,
            )
        except RateLimitError:
            await asyncio.sleep(self.retry_delay)
            return await self.generate(prompt, context, history, **kwargs)
        except Exception as e:
            raise RuntimeError(f"Anthropic error: {e}") from e

    async def stream_generate(
        self, prompt: str, context: Optional[str] = None,
        history: Optional[List[Any]] = None, **kwargs: Any
    ) -> AsyncGenerator[str, None]:
        messages = [{"role": "user", "content": prompt}]
        if context:
            messages.insert(0, {"role": "user", "content": f"Context:\n{context}"})
        system_text = kwargs.get("system", "شما یک دستیار هوشمند حرفه‌ای هستید.")
        try:
            async with self.client.messages.stream(
                model=self.model_name,
                max_tokens=kwargs.get("max_tokens", self.max_tokens),
                temperature=kwargs.get("temperature", self.temperature),
                system=system_text,
                messages=messages,
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        except Exception as e:
            yield f"[خطا: {str(e)}]"

    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        # Anthropic embeddings از طریق Voyage AI یا OpenAI-compatible endpoint
        # در این نسخه، از یک proxy ساده استفاده می‌شود
        from app.services.ai.embeddings.openai_embedder import OpenAIEmbedder
        embedder = OpenAIEmbedder(
            api_key=self.api_key,
            base_url=self.base_url,
            model_name="text-embedding-3-small",
        )
        return await embedder.get_embeddings(texts)

    async def validate_connection(self) -> ConnectionStatus:
        start = time.time()
        try:
            # Anthropic مدل‌ها را از طریق /v1/models در endpoint سازگار ارائه می‌دهد
            # در پیاده‌سازی ساده، فقط یک تست سریع می‌کنیم
            await self.generate("Hello", max_tokens=10)
            return ConnectionStatus(is_connected=True, latency_ms=(time.time() - start) * 1000)
        except Exception as e:
            return ConnectionStatus(is_connected=False, error_message=str(e))

    async def analyze_image(self, image_data: Any, prompt: str = "توصیف تصویر") -> str:
        # Claude از Vision پشتیبانی می‌کند
        import base64
        try:
            b64 = base64.b64encode(image_data if isinstance(image_data, bytes) else image_data.read()).decode()
            resp = await self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64}},
                    ],
                }],
            )
            return resp.content[0].text
        except Exception as e:
            return f"[خطا در Vision Anthropic: {str(e)}]"

    async def transcribe_audio(self, audio_data: Any) -> str:
        # Anthropic مستقیماً Whisper ندارد؛ از fallback به OpenAI استفاده می‌شود
        from .openai_provider import OpenAIProvider
        openai_p = OpenAIProvider(api_key=self.api_key)
        return await openai_p.transcribe_audio(audio_data)

    def supports_vision(self) -> bool:
        return True

    def supports_audio(self) -> bool:
        return True

    def supports_persian(self) -> bool:
        return True

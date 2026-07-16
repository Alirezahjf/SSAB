"""
پیاده‌سازی Provider برای OpenAI (GPT-4, GPT-3.5, GPT-4o)
------------------------------------------------------
این Provider از SDK رسمی openai و langchain-openai استفاده می‌کند.
قابلیت Streaming، Embedding، Vision و Function Calling را پشتیبانی می‌کند.
"""

import time
import asyncio
from typing import List, Optional, Any, AsyncGenerator, Dict

from openai import AsyncOpenAI, APIError, RateLimitError, APIConnectionError

from .base_provider import BaseAIProvider, GenerationResult, ConnectionStatus, ModelInfo, PricingInfo


class OpenAIProvider(BaseAIProvider):
    """Provider سازگار با OpenAI (GPT-4o, GPT-4, GPT-3.5, Embeddings)."""

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        model_name: str = "gpt-4o",
        embedding_model: str = "text-embedding-3-small",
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
            api_key=api_key,
            base_url=base_url,
            model_name=model_name,
            max_tokens=max_tokens,
            temperature=temperature,
            timeout=timeout,
            max_retries=max_retries,
            retry_delay=retry_delay,
            custom_headers=custom_headers,
            proxy=proxy,
            fallback_provider_name=fallback_provider_name,
        )
        self.embedding_model = embedding_model
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            default_headers=self.custom_headers,
        )

    async def generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        history: Optional[List[Any]] = None,
        **kwargs: Any,
    ) -> GenerationResult:
        messages = [{"role": "system", "content": "شما یک دستیار هوشمند حرفه‌ای هستید."}]
        if context:
            messages.append({"role": "system", "content": f"اسناد مرتبط:\n{context}"})
        if history:
            for msg in history[-10:]:
                if hasattr(msg, "type"):
                    role = msg.type if msg.type in ("human", "user", "assistant", "ai", "system") else "user"
                    messages.append({"role": role, "content": msg.content or msg})
                else:
                    messages.append({"role": "user", "content": str(msg)})
        messages.append({"role": "user", "content": prompt})

        try:
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_tokens=kwargs.get("max_tokens", self.max_tokens),
                temperature=kwargs.get("temperature", self.temperature),
            )
            content = response.choices[0].message.content or ""
            return GenerationResult(
                content=content,
                model=self.model_name,
                usage_tokens=response.usage.total_tokens if response.usage else None,
                finish_reason=response.choices[0].finish_reason,
                provider_name=self.provider_name,
            )
        except RateLimitError as e:
            await asyncio.sleep(self.retry_delay)
            return await self.generate(prompt, context, history, **kwargs)
        except (APIConnectionError, APIError) as e:
            raise ConnectionError(f"OpenAI connection error: {e}") from e
        except Exception as e:
            raise RuntimeError(f"OpenAI generation error: {e}") from e

    async def stream_generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        history: Optional[List[Any]] = None,
        **kwargs: Any,
    ) -> AsyncGenerator[str, None]:
        messages = [{"role": "system", "content": "شما یک دستیار هوشمند حرفه‌ای هستید."}]
        if context:
            messages.append({"role": "system", "content": f"اسناد مرتبط:\n{context}"})
        messages.append({"role": "user", "content": prompt})

        try:
            stream = await self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_tokens=kwargs.get("max_tokens", self.max_tokens),
                temperature=kwargs.get("temperature", self.temperature),
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content if chunk.choices else None
                if delta:
                    yield delta
        except Exception as e:
            yield f"[خطا در Streaming: {str(e)}]"

    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        try:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=texts,
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            raise RuntimeError(f"OpenAI embedding error: {e}") from e

    async def validate_connection(self) -> ConnectionStatus:
        start = time.time()
        try:
            await self.client.models.list()
            latency = (time.time() - start) * 1000
            return ConnectionStatus(
                is_connected=True,
                latency_ms=latency,
                available_models=[m.id for m in (await self.client.models.list()).data],
            )
        except Exception as e:
            return ConnectionStatus(
                is_connected=False,
                latency_ms=0.0,
                error_message=str(e),
            )

    async def analyze_image(self, image_data: Any, prompt: str = "این تصویر را توصیف کن.") -> str:
        import base64
        if isinstance(image_data, bytes):
            b64 = base64.b64encode(image_data).decode()
        else:
            b64 = str(image_data)
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}]},
                ],
                max_tokens=500,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            return f"[خطا در تحلیل تصویر: {str(e)}]"

    async def transcribe_audio(self, audio_data: Any) -> str:
        try:
            from tempfile import NamedTemporaryFile
            import openai
            with NamedTemporaryFile(suffix=".mp3", delete=False) as f:
                f.write(audio_data if isinstance(audio_data, bytes) else audio_data.read() if hasattr(audio_data, "read") else str(audio_data).encode())
                temp_path = f.name
            with open(temp_path, "rb") as audio_file:
                transcript = await self.client.audio.transcriptions.create(
                    model="whisper-1", file=audio_file,
                )
            return transcript.text
        except Exception as e:
            return f"[خطا در تبدیل صوت: {str(e)}]"

    def supports_vision(self) -> bool:
        return True

    def supports_audio(self) -> bool:
        return True

    def supports_persian(self) -> bool:
        return True

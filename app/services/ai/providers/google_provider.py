"""
Provider برای Google (Gemini Pro, Gemini Flash)
------------------------------------------------------
"""
import asyncio
import time
from typing import List, Optional, Any, AsyncGenerator, Dict

import google.generativeai as genai

from .base_provider import BaseAIProvider, GenerationResult, ConnectionStatus


class GoogleProvider(BaseAIProvider):
    """Provider برای مدل‌های Google Gemini."""

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        model_name: str = "gemini-1.5-pro",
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
        genai.configure(api_key=api_key)
        self.client = genai.GenerativeModel(self.model_name)

    async def generate(self, prompt: str, context: Optional[str] = None,
                       history: Optional[List[Any]] = None, **kwargs) -> GenerationResult:
        full_prompt = f"Context:\n{context}\n\nQuestion:\n{prompt}" if context else prompt
        try:
            resp = await asyncio.to_thread(
                self.client.generate_content,
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=kwargs.get("max_tokens", self.max_tokens),
                    temperature=kwargs.get("temperature", self.temperature),
                ),
            )
            text = resp.text if hasattr(resp, "text") else str(resp)
            return GenerationResult(
                content=text, model=self.model_name, provider_name=self.provider_name,
            )
        except Exception as e:
            raise RuntimeError(f"Google error: {e}") from e

    async def stream_generate(self, prompt: str, context: Optional[str] = None,
                              history: Optional[List[Any]] = None, **kwargs) -> AsyncGenerator[str, None]:
        full_prompt = f"Context:\n{context}\n\nQuestion:\n{prompt}" if context else prompt
        try:
            resp = await asyncio.to_thread(
                self.client.generate_content,
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=kwargs.get("max_tokens", self.max_tokens),
                    temperature=kwargs.get("temperature", self.temperature),
                ),
                stream=True,
            )
            for chunk in resp:
                yield chunk.text if chunk.text else ""
        except Exception as e:
            yield f"[خطا: {str(e)}]"

    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        # از openai embedder به عنوان fallback استفاده می‌شود
        from .openai_provider import OpenAIProvider
        embedder = OpenAIProvider(api_key=self.api_key, model_name="text-embedding-3-small")
        return await embedder.get_embeddings(texts)

    async def validate_connection(self) -> ConnectionStatus:
        start = time.time()
        try:
            await self.generate("سلام", max_tokens=5)
            return ConnectionStatus(is_connected=True, latency_ms=(time.time() - start) * 1000)
        except Exception as e:
            return ConnectionStatus(is_connected=False, error_message=str(e))

    async def analyze_image(self, image_data, prompt="توصیف تصویر") -> str:
        try:
            vision_model = genai.GenerativeModel("gemini-1.5-pro-vision")
            import base64
            b64 = base64.b64encode(image_data if isinstance(image_data, bytes) else image_data.read()).decode()
            resp = await asyncio.to_thread(
                vision_model.generate_content,
                [prompt, {"mime_type": "image/png", "data": b64}],
            )
            return resp.text if resp.text else ""
        except Exception as e:
            return f"[خطا در Vision Google: {str(e)}]"

    async def transcribe_audio(self, audio_data: Any) -> str:
        return "[Google مستقیماً Whisper ندارد - از OpenAI fallback استفاده کنید.]"

    def supports_vision(self) -> bool:
        return True

    def supports_audio(self) -> bool:
        return False

    def supports_persian(self) -> bool:
        return True

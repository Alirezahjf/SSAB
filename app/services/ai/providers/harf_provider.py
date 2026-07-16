"""
[ایرانی] Provider برای Harf AI
---------------------------------
با توجه به محدودیت مستندات عمومی در زمان تحقیق، این Provider
به عنوان یک Custom Adapter با endpoint قابل تنظیم پیاده‌سازی شده است.
در صورت کشف مستندات دقیق، endpoint و مدل باید به‌روزرسانی شود.
"""
from typing import Optional, Dict
from .custom_provider import CustomProvider


class HarfProvider(CustomProvider):
    """Provider ایرانی Harf AI (بر اساس Custom Adapter)."""

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = "https://harf.ai/api/v1",
        model_name: str = "harf-default",
        max_tokens: int = 2048,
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

    def supports_persian(self) -> bool:
        return True

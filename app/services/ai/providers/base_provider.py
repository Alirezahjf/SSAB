"""
ماژول پایه و انتزاعی ارائه‌دهندگان هوش مصنوعی (Abstract Base Provider)
-------------------------------------------------------------------
این ماژول کلاس پایه انتزاعی برای تمامی AI Providers را تعریف می‌کند.
هر Provider باید تمام متدهای اجباری را پیاده‌سازی کند تا سیستم RAG
بدون تغییر کدهای اصلی قابل گسترش و تعویض باشد (SOLID - Open/Closed).
"""

from abc import ABC, abstractmethod
from typing import List, Optional, AsyncGenerator, Dict, Any
from dataclasses import dataclass


@dataclass
class GenerationResult:
    """نتیجه تولید پاسخ توسط مدل زبانی."""
    content: str
    model: str
    usage_tokens: Optional[int] = None
    finish_reason: Optional[str] = None
    provider_name: str = "unknown"


@dataclass
class ModelInfo:
    """اطلاعات مدل زبانی."""
    id: str
    display_name: str
    context_length: int = 4096
    supports_vision: bool = False
    supports_audio: bool = False


@dataclass
class ConnectionStatus:
    """وضعیت اتصال به Provider."""
    is_connected: bool
    latency_ms: float
    error_message: Optional[str] = None
    available_models: List[str] = None


@dataclass
class PricingInfo:
    """اطلاعات قیمت‌گذاری Provider."""
    input_price_per_1k: float = 0.0
    output_price_per_1k: float = 0.0
    currency: str = "USD"


@dataclass
class RateLimitInfo:
    """اطلاعات محدودیت نرخ درخواست."""
    requests_per_minute: int = 0
    tokens_per_minute: int = 0
    concurrent_requests: int = 0


class BaseAIProvider(ABC):
    """
    کلاس پایه انتزاعی (Abstract Base) برای همه AI Providers.
    
    هر Provider جدید (OpenAI، Anthropic، GapGPT، Awan و ...) باید از این کلاس
    ارث‌بری کرده و تمام متدهای abstract را پیاده‌سازی کند.
    
    این طراحی تضمین می‌کند که تعویض Provider هیچ‌وقت کد RAG را خراب نکند (LSP).
    """

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        model_name: str = "",
        max_tokens: int = 4096,
        temperature: float = 0.7,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        custom_headers: Optional[Dict[str, str]] = None,
        proxy: Optional[str] = None,
        fallback_provider_name: Optional[str] = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url or ""
        self.model_name = model_name
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.custom_headers = custom_headers or {}
        self.proxy = proxy
        self.fallback_provider_name = fallback_provider_name
        self.provider_name = self.__class__.__name__.replace("Provider", "").lower()

    # ==================== متدهای اجباری (Abstract) ====================

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        history: Optional[List[Any]] = None,
        **kwargs: Any,
    ) -> GenerationResult:
        """
        تولید پاسخ متنی از مدل زبانی.
        
        پارامترها:
            prompt (str): پرامپت اصلی کاربر.
            context (str): متن بازیابی‌شده از اسناد (RAG Context).
            history (List[Any]): تاریخچه مکالمه (اختیاری).
            **kwargs: پارامترهای اضافی مدل.
            
        خروجی:
            GenerationResult: نتیجه تولید شامل متن، مدل، توکن‌ها و ...
        """
        ...

    @abstractmethod
    async def stream_generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        history: Optional[List[Any]] = None,
        **kwargs: Any,
    ) -> AsyncGenerator[str, None]:
        """
        تولید پاسخ به صورت Streaming (جریان پیوسته).
        
        هر Provider که از Streaming پشتیبانی می‌کند باید این متد را پیاده‌سازی کند.
        """
        ...

    @abstractmethod
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        تولید Embedding (بردار عددی) برای متون ورودی.
        
        پارامترها:
            texts (List[str]): لیست متون برای تبدیل به بردار.
            
        خروجی:
            List[List[float]]: لیست بردارهای عددی.
        """
        ...

    @abstractmethod
    async def validate_connection(self) -> ConnectionStatus:
        """
        بررسی اتصال به Provider و بازگشت وضعیت.
        
        خروجی:
            ConnectionStatus: وضعیت اتصال، تأخیر و پیام خطا (در صورت وجود).
        """
        ...

    @abstractmethod
    async def analyze_image(
        self, image_data: Any, prompt: str = "این تصویر را توصیف کن."
    ) -> str:
        """تحلیل تصویر (Vision) و بازگشت توضیحات متنی."""
        ...

    @abstractmethod
    async def transcribe_audio(self, audio_data: Any) -> str:
        """تبدیل صوت به متن (Speech-to-Text)."""
        ...

    # ==================== متدهای اختیاری با پیاده‌سازی پیش‌فرض ====================

    async def count_tokens(self, text: str) -> int:
        """تخمین تعداد توکن‌ها (با استفاده از tiktoken در صورت وجود)."""
        try:
            import tiktoken
            encoding = tiktoken.get_encoding("cl100k_base")
            return len(encoding.encode(text))
        except Exception:
            # تخمین ساده: هر 4 کاراکتر ≈ 1 توکن
            return max(1, len(text) // 4)

    async def get_available_models(self) -> List[ModelInfo]:
        """لیست مدل‌های در دسترس Provider."""
        return [
            ModelInfo(
                id=self.model_name,
                display_name=self.model_name,
                context_length=self.max_tokens,
            )
        ]

    def get_pricing_info(self) -> PricingInfo:
        """اطلاعات قیمت‌گذاری (پیش‌فرض صفر برای سرویس‌های ایرانی)."""
        return PricingInfo()

    def get_rate_limits(self) -> RateLimitInfo:
        """اطلاعات محدودیت نرخ (پیش‌فرض نامحدود)."""
        return RateLimitInfo(requests_per_minute=100, tokens_per_minute=50000, concurrent_requests=10)

    def supports_vision(self) -> bool:
        """آیا Provider از تحلیل تصویر (Vision) پشتیبانی می‌کند؟"""
        return False

    def supports_audio(self) -> bool:
        """آیا Provider از پردازش صوت پشتیبانی می‌کند؟"""
        return False

    def supports_function_calling(self) -> bool:
        """آیا Provider از Function/Tool Calling پشتیبانی می‌کند؟"""
        return False

    def supports_persian(self) -> bool:
        """
        آیا Provider برای زبان فارسی بهینه شده است؟
        این ویژگی برای سرویس‌های ایرانی بسیار مهم است.
        """
        return False

    async def health_check(self) -> Dict[str, Any]:
        """بررسی سلامت کامل Provider."""
        status = await self.validate_connection()
        return {
            "provider": self.provider_name,
            "connected": status.is_connected,
            "latency_ms": status.latency_ms,
            "error": status.error_message,
            "models": [m.id for m in await self.get_available_models()],
            "supports_persian": self.supports_persian(),
        }

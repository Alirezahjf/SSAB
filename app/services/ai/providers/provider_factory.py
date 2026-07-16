"""
Factory Pattern برای ساخت Provider مناسب بر اساس نوع و تنظیمات
---------------------------------------------------------------
این ماژول Factory Pattern را برای ایجاد نمونه مناسب از AI Providers
پیاده‌سازی می‌کند. با تغییر نوع provider در تنظیمات، هیچ کد دیگری
نیاز به تغییر ندارد (SOLID - Open/Closed Principle).
"""
from typing import Optional, Dict, Any

from .base_provider import BaseAIProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .google_provider import GoogleProvider
from .groq_provider import GroqProvider
from .ollama_provider import OllamaProvider
from .openrouter_provider import OpenRouterProvider
from .gapgpt_provider import GapGPTProvider
from .avval_provider import AvvalProvider
from .awan_provider import AwanProvider
from .harf_provider import HarfProvider
from .custom_provider import CustomProvider


class ProviderFactory:
    """Factory برای ساخت Provider مناسب بر اساس نوع."""

    @staticmethod
    def create(
        provider_type: str,
        api_key: str,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        **kwargs: Any,
    ) -> BaseAIProvider:
        provider_type = provider_type.lower().strip()
        model_map = {
            "openai": (OpenAIProvider, model_name or "gpt-4o"),
            "anthropic": (AnthropicProvider, model_name or "claude-3-5-sonnet-20241022"),
            "google": (GoogleProvider, model_name or "gemini-1.5-pro"),
            "groq": (GroqProvider, model_name or "llama-3.1-70b-versatile"),
            "ollama": (OllamaProvider, model_name or "llama3.1"),
            "openrouter": (OpenRouterProvider, model_name or "openai/gpt-4o"),
            "gapgpt": (GapGPTProvider, model_name or "gpt-4o"),
            "avval": (AvvalProvider, model_name or "gpt-4o"),
            "awan": (AwanProvider, model_name or "llama-3.1-8b"),
            "harf": (HarfProvider, model_name or "harf-default"),
        }
        if provider_type == "custom" or provider_type not in model_map:
            return CustomProvider(
                api_key=api_key,
                base_url=base_url or kwargs.get("base_url"),
                model_name=model_name or kwargs.get("model_name", "custom-model"),
                **kwargs,
            )
        cls, default_model = model_map.get(provider_type, (CustomProvider, "custom"))
        return cls(
            api_key=api_key,
            base_url=base_url,
            model_name=model_name or default_model,
            **kwargs,
        )

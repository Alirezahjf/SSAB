"""
مدیریت قالب‌های پرامپت
----------------------
"""
from typing import Dict, Any


class PromptTemplate:
    """کلاس ساده برای مدیریت قالب‌های پرامپت."""

    def __init__(self, template_text: str) -> None:
        self.template_text = template_text

    def format(self, **kwargs: Any) -> str:
        return self.template_text.format(**kwargs)

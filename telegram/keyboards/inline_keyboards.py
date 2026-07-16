"""Inline Keyboards"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def get_provider_selection_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton("OpenAI", callback_data="provider_openai")],
        [InlineKeyboardButton("Anthropic", callback_data="provider_anthropic")],
        [InlineKeyboardButton("GapGPT", callback_data="provider_gapgpt")],
        [InlineKeyboardButton("Awan LLM", callback_data="provider_awan")],
        [InlineKeyboardButton("Ollama", callback_data="provider_ollama")],
    ]
    return InlineKeyboardMarkup(buttons)

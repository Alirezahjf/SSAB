"""Admin Keyboard"""
from telegram import ReplyKeyboardMarkup, KeyboardButton

def get_admin_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[KeyboardButton("📊 داشبورد"), KeyboardButton("⚙️ تنظیمات")], [KeyboardButton("📤 خروج")]],
        resize_keyboard=True,
    )

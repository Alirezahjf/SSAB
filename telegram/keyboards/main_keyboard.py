"""Main Keyboard"""
from telegram import ReplyKeyboardMarkup, KeyboardButton

def get_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[KeyboardButton("📋 اسناد"), KeyboardButton("💬 سوال جدید")]],
        resize_keyboard=True,
    )

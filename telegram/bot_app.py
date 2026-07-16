"""Telegram Bot App Entry Point"""
import asyncio
from telegram.bot import TelegramBotApp
from config import Config

def run_bot():
    bot = TelegramBotApp(Config.TELEGRAM.BOT_TOKEN)
    asyncio.run(bot.start())

if __name__ == "__main__":
    run_bot()

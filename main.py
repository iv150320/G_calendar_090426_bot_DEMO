import os
import json
import logging
import asyncio
from datetime import datetime
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

import google.generativeai as genai

# Load settings from environment variables
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") # User needs to provide this
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")
CALENDAR_ID = os.getenv("CALENDAR_ID", "primary")
SERVICE_ACCOUNT_FILE = os.getenv("SERVICE_ACCOUNT_FILE", "credentials.json")

# Initialize AI
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(GEMINI_MODEL)
else:
    logging.warning("GEMINI_API_KEY not found. AI features will be disabled.")
    model = None

# Initialize Bot
bot = Bot(token=TELEGRAM_TOKEN) if TELEGRAM_TOKEN else None
dp = Dispatcher()

# Setup Google Calendar
def get_calendar_service():
    if not os.path.exists(SERVICE_ACCOUNT_FILE):
        logging.warning(f"{SERVICE_ACCOUNT_FILE} not found. Calendar functionality will be disabled.")
        return None
    try:
        creds = Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE, 
            scopes=['https://www.googleapis.com/auth/calendar']
        )
        return build('calendar', 'v3', credentials=creds)
    except Exception as e:
        logging.error(f"Failed to initialize Google Calendar: {e}")
        return None

service = get_calendar_service()

logging.basicConfig(level=logging.INFO)

async def extract_event_data(audio_bytes: bytes):
    """Sends audio to Gemini for transcription and structuring."""
    if not model:
        raise Exception("AI Model not configured.")

    prompt = f"""
    Прослушай это голосовое сообщение и выдели событие для календаря.
    Текущее время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}, сегодня {datetime.now().strftime('%A')}.
    Верни ответ СТРОГО в формате JSON:
    {{
        "summary": "название события",
        "start_time": "ISO формат времени (YYYY-MM-DDTHH:MM:SS)",
        "end_time": "ISO формат времени через час после начала, если не указано иное",
        "description": "краткое описание если есть"
    }}
    Если дата или время не ясны, попробуй угадать исходя из контекста "сегодня/завтра".
    """
    
    # regular GenAI SDK uses dicts/lists for parts
    response = await asyncio.to_thread(
        model.generate_content, 
        [
            prompt,
            {"mime_type": "audio/ogg", "data": audio_bytes}
        ]
    )
    
    # Clean up markdown if present
    text_res = response.text.strip().replace("```json", "").replace("```", "")
    return json.loads(text_res)

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привет! Пришли мне голосовое сообщение с описанием события.")

@dp.message(F.voice)
async def handle_voice(message: types.Message):
    if not bot:
        return
    msg = await message.answer("Слушаю и планирую...")
    
    # Download file
    voice = message.voice
    file_info = await bot.get_file(voice.file_id)
    
    # Download as bytes directly
    file_data = await bot.download_file(file_info.file_path)
    audio_bytes = file_data.read()
    
    try:
        # AI Processing
        event_data = await extract_event_data(audio_bytes)
        
        if not service:
            await msg.edit_text(f"✅ AI распознал:\n📅 **{event_data['summary']}**\n⏰ {event_data['start_time']}\n⚠️ Но календарь не настроен (нет credentials.json).")
            return

        # Create event in Calendar
        event = {
            'summary': event_data['summary'],
            'description': event_data.get('description', ''),
            'start': {'dateTime': event_data['start_time'], 'timeZone': 'Europe/Moscow'},
            'end': {'dateTime': event_data['end_time'], 'timeZone': 'Europe/Moscow'},
        }
        
        created_event = service.events().insert(calendarId=CALENDAR_ID, body=event).execute()
        
        await msg.edit_text(
            f"✅ Событие добавлено!\n"
            f"📅 **{event_data['summary']}**\n"
            f"⏰ {event_data['start_time']}\n"
            f"🔗 [Открыть в календаре]({created_event.get('htmlLink')})",
            parse_mode="Markdown"
        )
    except Exception as e:
        error_msg = str(e)
        logging.error(f"Error processing voice: {error_msg}")
        
        hint = ""
        if "403" in error_msg:
            hint = "\n\n💡 Похоже, нужно включить Google Calendar API в консоли или поделиться календарем с сервис-аккаунтом."
        elif "404" in error_msg:
            hint = "\n\n💡 Ошибка модели (404). Проверьте ключ Gemini API или статус сервиса."
        elif "429" in error_msg:
            hint = "\n\n💡 Превышена квота Gemini API. Нужен менее затратный тариф/модель или увеличение лимита в Google AI Studio."
        
        await msg.edit_text(f"❌ Ошибка: {error_msg[:100]}...{hint}")

async def main():
    if not TELEGRAM_TOKEN:
        print("Error: TELEGRAM_TOKEN is not set.")
        return
    print(f"Starting bot...")
    # This will clear all pending updates that were sent while the bot was offline
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

import logging
import google.generativeai as genai
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
TELEGRAM_TOKEN = "8648737816:AAGkhItw-OukUBhuXQ1wdDFwcveJ5Fs4m9U"
GEMINI_KEY = "AIzaSyBHXEkNMNZZUxtzMIMjrCCXFOu8CHRXego"
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel(model_name="gemini-2.0-flash", system_instruction="Ty professionalniy yurist po rossiyskomu pravu s 20-letnim opytom. Vsegda ssylaytes na stati zakonov. Otvechay na russkom yazyke podrobno i strukturirovanno.")
sessions = {}

async def start(u, c):
    sessions[u.effective_user.id] = []
    await u.message.reply_text("Здравствуйте! Я юридический консультант по российскому праву. Задайте ваш вопрос.")

async def msg(u, c):
    uid = u.effective_user.id
    if uid not in sessions:
        sessions[uid] = []
    text = u.message.text.strip()
    await c.bot.send_chat_action(chat_id=u.effective_chat.id, action="typing")
    try:
        chat = model.start_chat(history=sessions[uid])
        r = chat.send_message(text)
        reply = r.text
        sessions[uid].append({"role": "user", "parts": [text]})
        sessions[uid].append({"role": "model", "parts": [reply]})
        if len(sessions[uid]) > 20:
            sessions[uid] = sessions[uid][-20:]
        await u.message.reply_text(reply[:4000])
    except Exception as e:
        await u.message.reply_text(f"Ошибка: {str(e)[:200]}")

app = Application.builder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, msg))
app.run_polling()

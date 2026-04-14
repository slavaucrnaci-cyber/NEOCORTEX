import os, json, httpx, asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

API_URL = os.getenv("AGENT_API_URL", "http://localhost:8000")
API_KEY = os.getenv("AGENT_API_KEY")
WS_URL = API_URL.replace("http", "ws").replace("https", "wss") + "/ws"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    text = update.message.text
    
    # Отправляем WebSocket-запрос
    async with httpx.AsyncClient() as client:
        ws = await client.websocket_connect(f"{WS_URL}/{chat_id}")
        await ws.send_json({"text": text})
        
        msg = await update.message.reply_text("⏳ Думаю...")
        full_response = ""
        
        async for chunk in ws.aiter_text():
            data = json.loads(chunk)
            if data["type"] == "chunk":
                full_response += data["token"]
                if len(full_response) % 40 == 0:  # Обновляем каждые ~40 токенов
                    await msg.edit_text(full_response, parse_mode="MarkdownV2")
            elif data["type"] == "done":
                await msg.edit_text(f"{full_response}\n\n📦 Snapshot: `{data['snapshot_id']}`", parse_mode="MarkdownV2")
                break

def run():
    app = Application.builder().token(os.getenv("TELEGRAM_BOT_TOKEN")).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    run()
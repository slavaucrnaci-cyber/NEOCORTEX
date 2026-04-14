import os, httpx, json
from slack_bolt.async_app import AsyncApp
from slack_bolt.adapter.fastapi import AsyncSlackRequestHandler

app = AsyncApp(token=os.getenv("SLACK_BOT_TOKEN"), signing_secret=os.getenv("SLACK_SIGNING_SECRET"))
handler = AsyncSlackRequestHandler(app)

@app.event("app_mention")
async def handle_mention(event, say, client):
    thread_ts = event.get("ts")
    channel = event["channel"]
    text = event["text"].replace(f"<@{event['user']}>", "").strip()
    
    await say(text="⏳ Интегратор обрабатывает...", thread_ts=thread_ts)
    
    async with httpx.AsyncClient() as hc:
        ws = await hc.websocket_connect(f"{os.getenv('AGENT_WS_URL')}/{channel}")
        await ws.send_json({"text": text})
        
        buffer = ""
        async for chunk in ws.aiter_text():
            data = json.loads(chunk)
            if data["type"] == "chunk":
                buffer += data["token"]
                if len(buffer) % 50 == 0:
                    await client.chat_update(channel=channel, ts=thread_ts, text=buffer)
            elif data["type"] == "done":
                await client.chat_update(channel=channel, ts=thread_ts, text=f"{buffer}\n📦 {data['snapshot_id']}")
                break

# Запуск через Uvicorn вместе с FastAPI или отдельно
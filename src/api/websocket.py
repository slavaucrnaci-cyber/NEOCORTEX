import json
import asyncio
from fastapi import WebSocket, WebSocketDisconnect
from langchain_core.callbacks import AsyncIteratorCallbackHandler
from src.graph.neocortex_graph import build_graph
from src.core.contracts import InputPayload
from src.config.settings import MAX_ITERATIONS

class WSManager:
    def __init__(self):
        self.connections: dict[str, WebSocket] = {}

    async def connect(self, ws: WebSocket, sid: str):
        await ws.accept()
        self.connections[sid] = ws

    def disconnect(self, sid: str):
        self.connections.pop(sid, None)

manager = WSManager()
graph = build_graph()

async def stream_session(ws: WebSocket, session_id: str, text: str):
    await manager.connect(ws, session_id)
    try:
        payload = InputPayload(text=text, session_id=session_id)
        state = {
            "input": payload, "iteration": 0,
            "obstacles": [], "human_review": False
        }

        # LangGraph streaming: получаем события по шагам
        async for event in graph.astream_events(state, version="v2"):
            kind = event.get("event")
            
            # LLM генерирует токены
            if kind == "on_chat_model_stream" and "chunk" in event.get("data", {}):
                token = event["data"]["chunk"].content
                await ws.send_text(json.dumps({
                    "type": "chunk", "token": token, "session_id": session_id
                }))
            
            # Завершение шагов агента
            elif kind == "on_chain_end":
                node = event.get("name")
                if node == "vcs_snapshot":
                    await ws.send_text(json.dumps({
                        "type": "done", 
                        "snapshot_id": event["data"]["output"].get("snapshot_id"),
                        "session_id": session_id
                    }))
            
            # Heartbeat (каждые 15с предотвращает таймауты NGINX/Cloud LB)
            await asyncio.sleep(0)

    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception as e:
        await ws.send_text(json.dumps({"type": "error", "message": str(e)}))
        manager.disconnect(session_id)
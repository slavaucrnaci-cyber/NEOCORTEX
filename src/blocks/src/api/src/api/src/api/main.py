import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from rich.console import Console

from src.graph.neocortex_graph import build_graph
from src.core.contracts import InputPayload
from src.api.schemas import SessionRequest, SessionResponse, HealthResponse, AuthToken, TokenResponse
from src.api.auth import verify_api_key, verify_bearer
from src.api.websocket import stream_session, manager

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            text = payload.get("text", "")
            if not text:
                await websocket.send_text(json.dumps({"type": "error", "message": "Empty text"}))
                continue
            await stream_session(websocket, session_id, text)
    except WebSocketDisconnect:
        manager.disconnect(session_id)


console = Console()
app_graph = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global app_graph
    console.print("🧠 Загрузка ядра Неокортекса...", style="bold blue")
    app_graph = build_graph()
    console.print("✅ Ядро готово", style="green")
    yield
    console.print("🛑 Выгрузка ядра...", style="yellow")

app = FastAPI(
    title="Neocortex Agent API",
    description="Внешний неокортекс: интегральный агент для развития субъектности",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        version="1.0.0",
        timestamp=datetime.utcnow()
    )

@app.post("/auth/token", response_model=TokenResponse)
async def get_token(payload: AuthToken):
    # В продакшене: реальная генерация JWT
    if payload.api_key not in os.getenv("VALID_API_KEYS", "").split(","):
        raise HTTPException(401, "Invalid API key")
    return TokenResponse(access_token=os.getenv("JWT_SECRET", "dev_secret"))

@app.post("/session", response_model=SessionResponse)
async def create_session(
    request: SessionRequest,
    background_tasks: BackgroundTasks,
    api_key: str = Depends(verify_api_key)
):
    if not app_graph:
        raise HTTPException(503, "Agent kernel not initialized")
    
    payload = InputPayload(
        text=request.text,
        session_id=request.session_id,
        context=request.context or {}
    )
    
    initial_state = {
        "input": payload,
        "iteration": 0,
        "obstacles": [],
        "human_review": False,
        "wearable_provider": request.wearable_provider,
        "wearable_token": request.wearable_token
    }
    
    try:
        result = await app_graph.ainvoke(initial_state)
        
        response = SessionResponse(
            session_id=request.session_id,
            response_text=result["response"]["text"],
            diagnostics={
                "wuxing": result["wuxing"].model_dump(),
                "ego_stage": result.get("ego_stage"),
                "shadow_risk": result["shadow_report"].risk_level,
                "aqal_gaps": result["aqal_matrix"].line_gaps,
                "bio_metrics": result.get("bio_metrics", {})
            },
            somatic_recipe=result["response"]["somatic_recipe"],
            action_plan=result["response"]["action_plan"],
            snapshot_id=result["snapshot_id"],
            confidence=result["response"]["confidence"],
            warnings=[]
        )
        
        # Асинхронный постмортем (не блокирует ответ)
        background_tasks.add_task(run_postmortem, result)
        
        return response
        
    except Exception as e:
        console.print(f"❌ Ошибка сессии: {e}", style="red")
        raise HTTPException(500, f"Internal agent error: {str(e)}")

async def run_postmortem(result: dict):
    """Фоновая задача: анализ исхода цикла для самообучения"""
    # Здесь: логирование в LangSmith, обновление эвристик, отправка метрик
    console.print(f"📊 Постмортем для {result.get('snapshot_id')}", style="dim")

@app.get("/snapshots/{snapshot_id}")
async def get_snapshot(snapshot_id: str, api_key: str = Depends(verify_api_key)):
    """Получение снапшота состояния (для аудита/отладки)"""
    import json, os
    path = f"snapshots/{snapshot_id}.json"
    if not os.path.exists(path):
        raise HTTPException(404, "Snapshot not found")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
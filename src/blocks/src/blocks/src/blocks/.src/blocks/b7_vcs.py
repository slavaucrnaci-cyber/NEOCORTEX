import os, json, hashlib
from datetime import datetime
from src.core.agent_state import AgentState
from src.core.contracts import StateSnapshot

SNAP_DIR = "snapshots"

async def save_snapshot(state: AgentState) -> dict:
    """Контроль версий состояния + хеширование + индексация"""
    os.makedirs(SNAP_DIR, exist_ok=True)
    ts = datetime.utcnow().isoformat()
    payload = {k: v for k, v in state.items() if k != "input"}
    h = hashlib.sha256(json.dumps(payload, default=str).encode()).hexdigest()[:8]
    ver_id = f"{ts}_{h}"
    
    snap = StateSnapshot(
        version=ver_id, state_hash=h, timestamp=datetime.utcnow(),
        data=payload, rollback_available=True
    )
    
    path = os.path.join(SNAP_DIR, f"{ver_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        f.write(snap.model_dump_json(indent=2))
        
    return {"snapshot_id": ver_id}
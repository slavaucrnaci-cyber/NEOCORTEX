import os, json, hashlib
from datetime import datetime
from google.cloud import storage

GCS_BUCKET = os.getenv("GCS_SNAPSHOT_BUCKET", "neocortex-snapshots")

async def save_snapshot(state: dict) -> dict:
    ts = datetime.utcnow().isoformat()
    payload = {k: v for k, v in state.items() if k not in ["input", "wuxing"]}
    h = hashlib.sha256(json.dumps(payload, default=str).encode()).hexdigest()[:8]
    ver_id = f"{ts}_{h}"
    
    # Fallback на локальный диск в dev, GCS в prod
    if os.getenv("ENV") == "prod":
        client = storage.Client()
        bucket = client.bucket(GCS_BUCKET)
        blob = bucket.blob(f"vcs/{ver_id}.json")
        blob.upload_from_string(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        os.makedirs("snapshots", exist_ok=True)
        with open(f"snapshots/{ver_id}.json", "w") as f:
            json.dump(payload, f, indent=2)
            
    return {"snapshot_id": ver_id}
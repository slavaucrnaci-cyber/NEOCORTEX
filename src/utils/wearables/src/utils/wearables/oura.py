import aiohttp
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from .base import WearableClient

class OuraClient(WearableClient):
    """Клиент для Oura Cloud API v2"""
    
    BASE_URL = "https://api.ouraring.com/v2"
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.token: Optional[str] = None
    
    async def connect(self, token: str) -> bool:
        self.token = token
        self.session = aiohttp.ClientSession(
            headers={"Authorization": f"Bearer {token}"}
        )
        return True
    
    async def get_daily_metrics(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        if not self.session:
            raise RuntimeError("Call connect() first")
        
        target_date = (date or datetime.utcnow()).strftime("%Y-%m-%d")
        
        # Запрос данных сна и готовности
        async with self.session.get(
            f"{self.BASE_URL}/usercollection/daily_sleep",
            params={"start_date": target_date, "end_date": target_date}
        ) as resp:
            sleep_data = await resp.json()
        
        async with self.session.get(
            f"{self.BASE_URL}/usercollection/daily_readiness",
            params={"start_date": target_date, "end_date": target_date}
        ) as resp:
            readiness_data = await resp.json()
        
        # Нормализация
        sleep = sleep_data.get("sleep", [{}])[0] if sleep_data.get("sleep") else {}
        readiness = readiness_data.get("readiness", [{}])[0] if readiness_data.get("readiness") else {}
        
        return {
            "hrv": sleep.get("hrv_balance", 0),
            "resting_hr": sleep.get("resting_heart_rate", 0),
            "sleep_score": sleep.get("score", 0),
            "recovery_score": readiness.get("score", 0),
            "stress_level": self._classify_stress(readiness.get("score", 50)),
            "source": "oura",
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _classify_stress(self, score: float) -> str:
        if score >= 70: return "low"
        if score >= 40: return "medium"
        return "high"
    
    async def close(self):
        if self.session:
            await self.session.close()
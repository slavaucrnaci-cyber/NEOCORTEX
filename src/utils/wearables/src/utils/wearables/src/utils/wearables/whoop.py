import aiohttp
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, AsyncGenerator
from .base import WearableClient

class WhoopClient(WearableClient):
    """Клиент для Whoop API v4 (OAuth 2.0)"""
    
    BASE_URL = "https://api.whoop.com/v4"
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.access_token: Optional[str] = None
    
    async def connect(self, token: str) -> bool:
        # Whoop использует bearer token после OAuth-флоу
        self.access_token = token
        self.session = aiohttp.ClientSession(
            headers={"Authorization": f"Bearer {token}"}
        )
        return True
    
    async def get_daily_metrics(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        if not self.session:
            raise RuntimeError("Call connect() first")
        
        target_date = (date or datetime.utcnow()).strftime("%Y-%m-%d")
        
        # Запрос данных цикла восстановления
        async with self.session.get(
            f"{self.BASE_URL}/api/recovery",
            params={"start": f"{target_date}T00:00:00Z", "end": f"{target_date}T23:59:59Z"}
        ) as resp:
            recovery_data = await resp.json()
        
        # Запрос данных сна
        async with self.session.get(
            f"{self.BASE_URL}/api/sleep",
            params={"start": f"{target_date}T00:00:00Z", "end": f"{target_date}T23:59:59Z"}
        ) as resp:
            sleep_data = await resp.json()
        
        # Нормализация
        recovery = recovery_data.get("recovery", [{}])[0] if recovery_data.get("recovery") else {}
        sleep = sleep_data.get("sleep", [{}])[0] if sleep_data.get("sleep") else {}
        
        return {
            "hrv": recovery.get("hrv", 0),
            "resting_hr": recovery.get("resting_heart_rate", 0),
            "sleep_score": sleep.get("score", 0),
            "recovery_score": recovery.get("score", 0),
            "stress_level": self._classify_stress(recovery.get("score", 50)),
            "strain": recovery.get("strain", 0),  # Whoop-specific
            "source": "whoop",
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def get_realtime_stream(self) -> AsyncGenerator[Dict[str, Any], None]:
        """Whoop не предоставляет настоящий realtime, эмулируем поллинг"""
        while True:
            metrics = await self.get_daily_metrics()
            yield metrics
            await asyncio.sleep(300)  # 5 минут
    
    def _classify_stress(self, score: float) -> str:
        if score >= 67: return "low"
        if score >= 34: return "medium"
        return "high"
    
    async def close(self):
        if self.session:
            await self.session.close()
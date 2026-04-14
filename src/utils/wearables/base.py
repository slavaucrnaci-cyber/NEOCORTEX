from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

class WearableClient(ABC):
    """Абстрактный базовый клиент для носимых устройств"""
    
    @abstractmethod
    async def connect(self, token: str) -> bool:
        pass
    
    @abstractmethod
    async def get_daily_metrics(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        """Возвращает нормализованные метрики:
        - hrv: float (мс)
        - resting_hr: int (уд/мин)
        - sleep_score: float (0-100)
        - recovery_score: float (0-100)
        - stress_level: "low|medium|high"
        """
        pass
    
    @abstractmethod
    async def get_realtime_stream(self) -> AsyncGenerator[Dict[str, Any], None]:
        """Опционально: поток реальных данных (для live-режима)"""
        pass
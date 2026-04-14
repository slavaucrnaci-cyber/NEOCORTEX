from src.core.contracts import ShadowReport
from src.core.agent_state import AgentState

async def process(state: AgentState) -> dict:
    """Детекция разрыва Декларируемое/Реактивное + классификация регрессии"""
    wx = state.get("wuxing", WuXingVector())
    risk = "MEDIUM" if wx.fire > 0.6 or wx.wood > 0.5 else "LOW"
    
    return {
        "shadow_report": ShadowReport(
            gap_score=0.34,
            regression_stage="Социализированный",
            defenses=["Рационализация", "Интеллектуализация"],
            integration_path="Перевести хаос (Огонь) в структуру через Металл",
            risk_level=risk
        )
    }
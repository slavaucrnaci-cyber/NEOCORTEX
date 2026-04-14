from typing import TypedDict, Optional, List
from src.core.contracts import InputPayload, ShadowReport, AQALMatrix, WuXingVector

class AgentState(TypedDict):
    input: InputPayload
    wuxing: Optional[WuXingVector]
    context_map: Optional[dict]
    shadow_report: Optional[ShadowReport]
    aqal_matrix: Optional[AQALMatrix]
    response: Optional[dict]
    iteration: int
    obstacles: List[str]
    human_review: bool
    snapshot_id: Optional[str]
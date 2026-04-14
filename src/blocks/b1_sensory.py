import json
from typing import Optional
from langchain_openai import ChatOpenAI
from src.core.contracts import WuXingVector, InputPayload
from src.core.agent_state import AgentState
from src.utils.prompts import WUXING_CLASSIFIER_PROMPT, EGO_STAGE_CLASSIFIER_PROMPT
from src.utils.wearables import get_wearable_client

llm = ChatOpenAI(model="gpt-4o", temperature=0.1)

async def process(state: AgentState) -> dict:
    """Мультиуровневый парсинг: семантика + У-Син + Эго-стадии + wearables"""
    payload = state["input"]
    
    # 1. Классификация У-Син через LLM
    wuxing_result = await WUXING_CLASSIFIER_PROMPT | llm | (lambda x: json.loads(x.content))
    wuxing_input = {"text": payload.text, "session_context": ""}
    wuxing_data = await wuxing_result.ainvoke(wuxing_input)
    
    wuxing = WuXingVector(
        wood=wuxing_data["wood"],
        fire=wuxing_data["fire"],
        earth=wuxing_data["earth"],
        metal=wuxing_data["metal"],
        water=wuxing_data["water"]
    )
    
    # 2. Классификация стадии Эго
    ego_result = await EGO_STAGE_CLASSIFIER_PROMPT | llm | (lambda x: json.loads(x.content))
    ego_input = {"text": payload.text, "historical_patterns": []}
    ego_data = await ego_result.ainvoke(ego_input)
    
    # 3. Интеграция wearables (если есть токен в env)
    bio_metrics = {}
    wearable_provider = state.get("wearable_provider")  # из конфига
    wearable_token = state.get("wearable_token")
    
    if wearable_provider and wearable_token:
        try:
            client = get_wearable_client(wearable_provider)
            await client.connect(wearable_token)
            bio_metrics = await client.get_daily_metrics()
            await client.close()
        except Exception as e:
            bio_metrics = {"error": str(e), "fallback": True}
    
    # 4. Обогащение состояния
    return {
        "wuxing": wuxing,
        "ego_stage": ego_data["loevinger_stage"],
        "ego_confidence": ego_data["confidence"],
        "bio_metrics": bio_metrics,
        "iteration": state.get("iteration", 0) + 1
    }
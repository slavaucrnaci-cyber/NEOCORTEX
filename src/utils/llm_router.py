from langsmith import traceable, Client

ls_client = Client()

@traceable(run_type="llm", name="wuxing_classifier")
async def classify_wuxing(text: str, context: str):
    # Ваш код вызова LLM
    pass
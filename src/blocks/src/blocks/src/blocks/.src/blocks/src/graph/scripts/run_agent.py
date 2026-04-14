import asyncio
from rich.console import Console
from src.graph.neocortex_graph import build_graph
from src.core.contracts import InputPayload

async def main():
    console = Console()
    app = build_graph()
    
    console.print("🧠 Инициализация Внешнего Неокортекса...", style="bold blue")
    payload = InputPayload(
        text="Чувствую перегруз, проект горит. Не могу остановиться, но силы на исходе.",
        session_id="sess_2026_001"
    )
    initial_state = {
        "input": payload, "iteration": 0,
        "obstacles": [], "human_review": False
    }

    result = await app.ainvoke(initial_state)

    console.rule("📊 ДИАГНОСТИКА")
    console.print(f"Итераций: {result['iteration']}")
    console.print(f"У-Син: {[f'{k}={v:.2f}' for k,v in result['wuxing'].model_dump().items()]}")
    console.print(f"Тень (risk): {result['shadow_report'].risk_level}")
    console.rule("💬 ОТВЕТ АГЕНТА")
    console.print(result['response']['text'])
    console.print(f"🔹 Тон: {result['response']['tone']}")
    console.print(f"🔹 Соматика: {result['response']['somatic_recipe']}")
    console.rule("📦 VCS")
    console.print(f"Снапшот сохранён: {result['snapshot_id']}")

if __name__ == "__main__":
    asyncio.run(main())
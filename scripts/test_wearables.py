import asyncio
import os
from src.utils.wearables import get_wearable_client

async def test_provider(provider: str, token: str):
    client = get_wearable_client(provider)
    await client.connect(token)
    metrics = await client.get_daily_metrics()
    print(f"{provider.upper()} metrics:", metrics)
    await client.close()

if __name__ == "__main__":
    provider = os.getenv("TEST_PROVIDER", "oura")
    token = os.getenv(f"{provider.upper()}_TOKEN")
    if not token:
        print(f"Set {provider.upper()}_TOKEN in .env")
        exit(1)
    asyncio.run(test_provider(provider, token))
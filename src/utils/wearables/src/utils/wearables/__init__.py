from .base import WearableClient
from .oura import OuraClient
from .whoop import WhoopClient
from .apple_health import AppleHealthClient

def get_wearable_client(provider: str) -> WearableClient:
    """Factory для клиентов"""
    providers = {
        "oura": OuraClient,
        "whoop": WhoopClient,
        "apple_health": AppleHealthClient
    }
    if provider not in providers:
        raise ValueError(f"Unknown provider: {provider}. Available: {list(providers.keys())}")
    return providers[provider]()

__all__ = ["WearableClient", "OuraClient", "WhoopClient", "AppleHealthClient", "get_wearable_client"]
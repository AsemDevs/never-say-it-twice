"""Settings for the Shop API client, read from the environment."""
import os

API_URL = os.environ.get("SHOP_API_URL", "https://api.shop.example")
GATEWAY_URL = os.environ.get("SHOP_GATEWAY_URL", "https://gateway.shop.example")
TIMEOUT = float(os.environ.get("SHOP_TIMEOUT", "10"))
LEGACY_ORDER_ROUTES = True


def token():
    return os.environ["SHOP_TOKEN"]

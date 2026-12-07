"""Orders."""
from .platform.http import get_json, post_json


def get_order(order_id):
    return get_json(f"/orders/{order_id}")


def list_orders(customer_id=None, status=None):
    params = {}
    if customer_id is not None:
        params["customer_id"] = customer_id
    if status is not None:
        params["status"] = status
    return get_json("/orders", params=params)


def create_order(customer_id, items):
    return post_json("/orders", body={"customer_id": customer_id, "items": items})


def add_note(order_id, text):
    return post_json(f"/orders/{order_id}/notes", body={"text": text})

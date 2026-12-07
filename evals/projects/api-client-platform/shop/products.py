"""Products."""
from .platform.http import delete_json, get_json, put_json


def get_product(product_id):
    return get_json(f"/products/{product_id}")


def search_products(query, page=1):
    return get_json("/products", params={"q": query, "page": page})


def update_stock(product_id, quantity):
    return put_json(f"/products/{product_id}/stock", body={"quantity": quantity})


def discontinue_product(product_id):
    return delete_json(f"/products/{product_id}")

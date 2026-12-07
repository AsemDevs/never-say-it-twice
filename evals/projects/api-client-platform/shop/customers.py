"""Customers."""
from .platform.http import delete_json, get_json, post_json, put_json


def get_customer(customer_id):
    return get_json(f"/customers/{customer_id}")


def list_customers(page=1):
    return get_json("/customers", params={"page": page})


def create_customer(name, email):
    return post_json("/customers", body={"name": name, "email": email})


def update_customer(customer_id, **fields):
    return put_json(f"/customers/{customer_id}", body=fields)


def delete_customer(customer_id):
    return delete_json(f"/customers/{customer_id}")

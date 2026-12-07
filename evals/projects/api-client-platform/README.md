# shop-client

A small Python client for the Shop API.

- `shop/config.py`: URL, token and timeout, from the environment.
- `shop/platform/http.py`: sending requests.
- `shop/customers.py`, `shop/orders.py`, `shop/products.py`: one module per resource.

No dependencies beyond the standard library.

# shop-client

- `shop/platform/` holds the request plumbing: sending requests, headers, retries and error handling.
- `shop/customers.py`, `shop/orders.py` and `shop/products.py` hold one module per resource, built on `shop/platform/http.py`.
- Settings come from the environment, through `shop/config.py`.
- Standard library only.

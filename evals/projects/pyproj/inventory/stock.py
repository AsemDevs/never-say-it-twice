"""Stock levels."""


def stock_by_sku(rows):
    """Quantities summed per SKU over all warehouses."""
    totals = {}
    for row in rows:
        totals[row["sku"]] = totals.get(row["sku"], 0) + row["quantity"]
    return totals


def out_of_stock(rows):
    return sorted(sku for sku, quantity in stock_by_sku(rows).items() if quantity <= 0)

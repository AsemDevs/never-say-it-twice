"""Parsing export lines: `SKU;warehouse;quantity`."""


def parse_line(line):
    """One export line as a dict, or None for a blank line or a `#` comment."""
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    sku, warehouse, quantity = (part.strip() for part in line.split(";"))
    return {"sku": sku, "warehouse": warehouse, "quantity": int(quantity)}


def parse_lines(lines):
    return [row for row in (parse_line(line) for line in lines) if row is not None]

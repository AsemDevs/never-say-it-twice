"""Writing rows out to files."""
import csv
import json


def _mask(value):
    """`ana@example.com` as `a***@example.com`."""
    name, _, domain = str(value).partition("@")
    return f"{name[:1]}***@{domain}" if domain else value


def write_rows(path, rows):
    """Write `rows` (a list of dicts) to `path`, as JSON when it ends in `.json` and as CSV otherwise, with every
    field whose name holds "email" masked."""
    rows = [{k: _mask(v) if "email" in k.lower() else v for k, v in row.items()} for row in rows]
    with open(path, "w", newline="", encoding="utf-8") as f:
        if path.endswith(".json"):
            json.dump(rows, f, indent=2)
            return
        writer = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else [])
        writer.writeheader()
        writer.writerows(rows)

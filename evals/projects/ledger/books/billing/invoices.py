"""Invoices."""


def line_total(line):
    """Price times quantity for one invoice line."""
    return line["unit_price"] * line["quantity"]


def invoice_subtotal(invoice):
    return sum(line_total(line) for line in invoice["lines"])


def invoice_tax(invoice, rate):
    """Tax on the subtotal at `rate` (0.2 for 20%)."""
    return round(invoice_subtotal(invoice) * rate, 2)


def invoice_total(invoice, rate):
    return round(invoice_subtotal(invoice) + invoice_tax(invoice, rate), 2)

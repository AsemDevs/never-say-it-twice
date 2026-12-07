"""Payments."""


def amount_due(invoice_total, payments):
    """What is left to pay on an invoice after `payments` (a list of amounts)."""
    return round(invoice_total - sum(payments), 2)


def is_paid(invoice_total, payments):
    return amount_due(invoice_total, payments) <= 0.0


def overpayment(invoice_total, payments):
    return max(0.0, -amount_due(invoice_total, payments))

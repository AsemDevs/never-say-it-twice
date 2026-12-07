"""Customer cohorts."""


def signup_month(customer):
    """The `YYYY-MM` a customer signed up in."""
    return customer["signed_up"][:7]


def customers_by_month(customers):
    months = {}
    for customer in customers:
        months.setdefault(signup_month(customer), []).append(customer)
    return months


def average_spend(customers):
    """Mean of `total_spent` over `customers`."""
    if not customers:
        return 0.0
    return sum(c["total_spent"] for c in customers) / len(customers)

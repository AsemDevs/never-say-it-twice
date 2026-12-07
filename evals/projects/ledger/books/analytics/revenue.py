"""Revenue figures."""


def total_revenue(orders):
    """Sum of order totals."""
    return sum(order["total"] for order in orders)


def revenue_by_day(orders):
    """Order totals summed per `day` (an ISO date string)."""
    days = {}
    for order in orders:
        days[order["day"]] = days.get(order["day"], 0.0) + order["total"]
    return days


def growth(previous, current):
    """Change from `previous` to `current` as a fraction (0.1 for 10%)."""
    if previous == 0:
        return 0.0
    return (current - previous) / previous

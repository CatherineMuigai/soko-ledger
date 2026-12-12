"""Break-even transport check for a complete basket."""
from decimal import Decimal
from ledger import Basket, money



def break_even_trip_for_b(a: Basket, b: Basket) -> Decimal | None:
    """Return the trip cost at which B ties A, or None for an incomplete basket.

    A negative result means B's stock alone costs more than A's total.
    """
    if a.total is None or b.subtotal is None:
        return None
    return money(a.total - b.subtotal)

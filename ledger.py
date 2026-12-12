"""Pure, deterministic basket comparisons. A missing price is not zero."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from statistics import median

CENT = Decimal("0.01")
PRODUCTS = {"Maize": "maize", "Beans": "beans", "Potatoes": "potatoes"}

def number(value):
    try:
        n = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Expected a non-negative number") from None
    if not n.is_finite() or n < 0:
        raise ValueError("Expected a non-negative number")
    return n

def money(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)

def per_kg(price, pack_kg=1):
    p, k = number(price), number(pack_kg)
    if not p or not k:
        raise ValueError("Price and package weight must be positive")
    return p / k

@dataclass(frozen=True)
class Basket:
    lines: dict
    missing: tuple
    trip: Decimal
    @property
    def subtotal(self):
        return None if self.missing else sum(self.lines.values(), Decimal(0))
    @property
    def total(self):
        return None if self.subtotal is None else money(self.subtotal + self.trip)

def basket(quantities, prices, trip):
    trip = money(number(trip))
    amounts = {name: number(value) for name, value in quantities.items()}
    amounts = {name: value for name, value in amounts.items() if value}
    if not amounts:
        raise ValueError("Add at least one item")
    lines, missing = {}, []
    for name, qty in amounts.items():
        rate = prices.get(name)
        if rate is None:
            missing.append(name)
            continue
        rate = number(rate)
        if rate == 0:
            raise ValueError("A zero price is not a valid quote")
        lines[name] = money(qty * rate)
    return Basket(lines, tuple(missing), trip)

def compare(a, b):
    if a.total is None or b.total is None:
        return {"winner": None, "saving": None, "flipped": False}
    diff = b.total - a.total
    base = b.subtotal - a.subtotal
    return {"winner": "A" if diff > 0 else "B" if diff < 0 else "tie",
            "saving": abs(diff), "flipped": diff * base < 0}

def historical(rows, market, month, price_type, product):
    series = [number(r["kes_per_kg"]) for r in rows if
              (r["market"], r["month"], r["price_type"], r["product"]) ==
              (market, month, price_type, product)]
    return median(series) if series else None


def break_even_trip_for_b(a: Basket, b: Basket) -> Decimal | None:
    """Return the trip cost at which B ties A, or None for an incomplete basket.

    A negative result means B's stock alone costs more than A's total.
    """
    if a.total is None or b.subtotal is None:
        return None
    return money(a.total - b.subtotal)

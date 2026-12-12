from decimal import Decimal
from unittest import TestCase
from ledger import basket, compare
from transport_threshold import break_even_trip_for_b

class TestBreakEven(TestCase):
    def test_manual_example(self):
        qty = {"Maize": 5, "Beans": 3, "Potatoes": 2}
        a = basket(qty, {"Maize": 55, "Beans": 118, "Potatoes": 63}, 60)
        for trip, winner in [(133, "B"), (134, "tie"), (135, "A")]:
            b = basket(qty, {"Maize": 48, "Beans": 107, "Potatoes": 60}, trip)
            self.assertEqual(break_even_trip_for_b(a, b), Decimal("134.00"))
            self.assertEqual(compare(a, b)["winner"], winner)

    def test_incomplete(self):
        a = basket({"Maize": 1}, {"Maize": 50}, 20)
        b = basket({"Maize": 1}, {"Maize": None}, 10)
        self.assertIsNone(break_even_trip_for_b(a, b))
        self.assertIsNone(break_even_trip_for_b(b, a))

    def test_zero_and_negative(self):
        a = basket({"Maize": 1}, {"Maize": 50}, 20)
        same = basket({"Maize": 1}, {"Maize": 70}, 10)
        higher = basket({"Maize": 1}, {"Maize": 80}, 10)
        self.assertEqual(break_even_trip_for_b(a, same), Decimal("0.00"))
        self.assertEqual(break_even_trip_for_b(a, higher), Decimal("-10.00"))

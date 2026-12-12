import unittest
from decimal import Decimal
from ledger import basket, compare, per_kg, historical

class LedgerTest(unittest.TestCase):
    def test_trip_changes_ranking(self):
        a = basket({"Maize":5}, {"Maize":55}, 60)
        b = basket({"Maize":5}, {"Maize":48}, 100)
        self.assertEqual(compare(a,b),{"winner":"A","saving":Decimal("5.00"),"flipped":True})
    def test_missing_price_is_not_ranked(self):
        a=basket({"Maize":5,"Beans":2},{"Maize":55},0)
        b=basket({"Maize":5,"Beans":2},{"Maize":48,"Beans":100},0)
        self.assertEqual(a.missing, ("Beans",))
        self.assertIsNone(a.total)
        self.assertIsNone(compare(a,b)["winner"])
    def test_zero_quantity_does_not_require_price(self):
        a=basket({"Maize":0,"Beans":"0.5"},{"Beans":"99.99"},7)
        self.assertEqual(a.total,Decimal("57.00"))
    def test_tie(self):
        self.assertEqual(compare(basket({"Maize":1},{"Maize":120},0),basket({"Maize":1},{"Maize":100},20))["winner"],"tie")
    def test_package_normalization_not_rounding_before_multiplication(self):
        self.assertEqual(per_kg(4500,90),Decimal(50))
        self.assertEqual(basket({"Maize":90},{"Maize":per_kg(4600,90)},0).total,Decimal("4600.00"))
    def test_bad_numbers(self):
        for bad in ("NaN","Infinity",-1):
            with self.assertRaises(ValueError): per_kg(bad)
        with self.assertRaises(ValueError): per_kg(20,0)
        with self.assertRaises(ValueError): basket({"Maize":0},{},0)
    def test_historical_no_rollover_or_price_type_mixing(self):
        rows=[dict(market="A",month="2026-01",price_type="Retail",product="Maize",kes_per_kg="40"),
              dict(market="A",month="2026-01",price_type="Retail",product="Maize",kes_per_kg="60"),
              dict(market="A",month="2026-01",price_type="Wholesale",product="Maize",kes_per_kg="10")]
        self.assertEqual(historical(rows,"A","2026-01","Retail","Maize"),Decimal(50))
        self.assertIsNone(historical(rows,"A","2026-02","Retail","Maize"))
if __name__ == "__main__": unittest.main()

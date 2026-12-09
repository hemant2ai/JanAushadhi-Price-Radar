import unittest
from sync_medicines import normalize_catalog


class TestJanAushadhiRadar(unittest.TestCase):
    def test_normalize_catalog_savings(self) -> None:
        raw = [
            {"DrugCode": 1, "GenericName": "Aceclofenac 100mg + Paracetamol 325mg", "UnitSize": "10's", "MRP": 10, "GroupName": "Analgesic", "comparePrice": "₹ 50", "compareQuant": "10 tabs"},
            {"DrugCode": 2, "GenericName": "Zero MRP Item", "UnitSize": "10's", "MRP": 0, "GroupName": "Other"},
        ]
        rows = normalize_catalog(raw)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Savings_INR"], 40.0)
        self.assertEqual(rows[0]["Savings_Pct"], 80.0)


if __name__ == "__main__":
    unittest.main()

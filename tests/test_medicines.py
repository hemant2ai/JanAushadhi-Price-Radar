import unittest

from sync_medicines import (
    BRAND_ALIASES,
    classify_product_category,
    detect_mrp_changes,
    normalize_catalog,
    parse_unit_price,
)


class TestJanAushadhiRadar(unittest.TestCase):
    def test_brand_aliases_and_unit_price(self) -> None:
        petril = [b for b in BRAND_ALIASES if b["brand"].lower() == "petril"]
        self.assertTrue(petril)
        self.assertEqual(petril[0]["salt"], "clonazepam")
        self.assertEqual(petril[0]["company"], "Micro Labs")
        self.assertEqual(parse_unit_price(15.0, "10's"), 1.5)
        self.assertIsNone(parse_unit_price(45.0, "100ml"))

    def test_category_splitting(self) -> None:
        self.assertEqual(classify_product_category("Paracetamol Tablets IP 500mg", "Analgesic"), "Medicines")
        self.assertEqual(classify_product_category("Disposable Syringe 5ml", "Surgical"), "Surgical & Consumables")
        self.assertEqual(classify_product_category("Malt Based Food 500g", "General"), "Nutraceuticals & Food")
        self.assertEqual(classify_product_category("Ceftriaxone Injection 1g", "Antibiotics"), "Vaccines & Injectables")

    def test_ci_gate_quarantines_duplicate_and_extreme_retail_prices(self) -> None:
        raw = [
            {"DrugCode": "1", "GenericName": "Drug A", "GroupName": "Group1", "UnitSize": "10s", "MRP": "10", "comparePrice": "590"},
            {"DrugCode": "2", "GenericName": "Drug B", "GroupName": "Group2", "UnitSize": "10s", "MRP": "15", "comparePrice": "590"},
            {"DrugCode": "3", "GenericName": "Drug C", "GroupName": "Group3", "UnitSize": "10s", "MRP": "20", "comparePrice": "590"},
            {"DrugCode": "4", "GenericName": "Malt Sachet", "GroupName": "Nutra", "UnitSize": "10g", "MRP": "10", "comparePrice": "44839"},
            {"DrugCode": "5", "GenericName": "Valid Tab", "GroupName": "Analgesic", "UnitSize": "10s", "MRP": "12", "comparePrice": "40"},
        ]
        rows = normalize_catalog(raw)
        by_code = {r["DrugCode"]: r for r in rows}

        # Shared across 3 groups -> quarantined
        self.assertEqual(by_code["1"]["Retail_Status"], "quarantined")
        self.assertIsNone(by_code["1"]["Validated_Retail_MRP_INR"])
        # >95% savings -> quarantined
        self.assertEqual(by_code["4"]["Retail_Status"], "quarantined")
        self.assertIn("extreme_savings_gt_95pct", by_code["4"]["Validation_Flags"])
        # Valid item passes automated gates
        self.assertEqual(by_code["5"]["Retail_Status"], "under_audit_passed_gates")
        self.assertEqual(by_code["5"]["Validated_Retail_MRP_INR"], 40.0)

    def test_mrp_change_detection(self) -> None:
        prev = {"latest_mrp_by_code": {"100": 10.0}, "recent_changes": []}
        cur = [{"DrugCode": "100", "GenericName": "Test Tab", "MRP_INR": 12.0}]
        hist = detect_mrp_changes(cur, prev, "2026-12-09T00:00:00Z")
        self.assertEqual(hist["changes_detected_last_run"], 1)
        self.assertEqual(hist["recent_changes"][0]["old_mrp"], 10.0)
        self.assertEqual(hist["recent_changes"][0]["new_mrp"], 12.0)


if __name__ == "__main__":
    unittest.main()

"""Sync PMBJP Jan Aushadhi catalog, split product categories, quarantine unvalidated
retail price outliers, track MRP changes over time, and export JSON/CSV/README.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
CATALOG_URL = "https://raw.githubusercontent.com/Achyutem/JanAushadhi/main/ProductList.json"
CSV_PATH = ROOT / "jan_aushadhi_catalog.csv"
JSON_PATH = ROOT / "data" / "medicines.json"
HISTORY_PATH = ROOT / "data" / "history.json"
README_PATH = ROOT / "README.md"

FIELDNAMES = [
    "DrugCode",
    "GenericName",
    "ProductCategory",
    "GroupName",
    "UnitSize",
    "MRP_INR",
    "UnitPrice_INR",
    "Retail_Status",
    "Validated_Retail_MRP_INR",
    "Validated_Savings_Pct",
    "Validation_Flags",
]

# Curated Indian prescription brand -> manufacturer -> generic salt lookup.
# Verified against GenericName substrings present in the Jan Aushadhi catalog.
BRAND_ALIASES: list[dict[str, str]] = [
    {"brand": "Petril", "company": "Micro Labs", "salt": "clonazepam"},
    {"brand": "Petril MD", "company": "Micro Labs", "salt": "clonazepam"},
    {"brand": "Petril Plus", "company": "Micro Labs", "salt": "escitalopram"},
    {"brand": "Clonotril", "company": "Torrent", "salt": "clonazepam"},
    {"brand": "Rivotril", "company": "Roche / Abbott", "salt": "clonazepam"},
    {"brand": "Zapiz", "company": "Intas", "salt": "clonazepam"},
    {"brand": "Dolo 650", "company": "Micro Labs", "salt": "paracetamol"},
    {"brand": "Calpol", "company": "GSK", "salt": "paracetamol"},
    {"brand": "Crocin", "company": "Haleon / GSK", "salt": "paracetamol"},
    {"brand": "Augmentin", "company": "GSK", "salt": "amoxycillin"},
    {"brand": "Moxikind CV", "company": "Mankind", "salt": "amoxycillin"},
    {"brand": "Clavam", "company": "Alkem", "salt": "amoxycillin"},
    {"brand": "Pan 40", "company": "Alkem", "salt": "pantoprazole"},
    {"brand": "Pan-D", "company": "Alkem", "salt": "pantoprazole"},
    {"brand": "Pantocid", "company": "Sun Pharma", "salt": "pantoprazole"},
    {"brand": "Razo", "company": "Dr. Reddy's", "salt": "rabeprazole"},
    {"brand": "Omez", "company": "Dr. Reddy's", "salt": "omeprazole"},
    {"brand": "Telma", "company": "Glenmark", "salt": "telmisartan"},
    {"brand": "Telmikind", "company": "Mankind", "salt": "telmisartan"},
    {"brand": "Tazloc", "company": "USV", "salt": "telmisartan"},
    {"brand": "Glycomet", "company": "USV", "salt": "metformin"},
    {"brand": "Glycomet-GP", "company": "USV", "salt": "glimepiride"},
    {"brand": "Amaryl", "company": "Sanofi", "salt": "glimepiride"},
    {"brand": "Gemer", "company": "Sun Pharma", "salt": "glimepiride"},
    {"brand": "Atorva", "company": "Zydus", "salt": "atorvastatin"},
    {"brand": "Lipitor / Tonact", "company": "Lupin", "salt": "atorvastatin"},
    {"brand": "Rosuvas", "company": "Sun Pharma", "salt": "rosuvastatin"},
    {"brand": "Rozavel", "company": "Sun Pharma", "salt": "rosuvastatin"},
    {"brand": "Azithral", "company": "Alembic", "salt": "azithromycin"},
    {"brand": "Azee", "company": "Cipla", "salt": "azithromycin"},
    {"brand": "Montair LC", "company": "Cipla", "salt": "montelukast"},
    {"brand": "Telekast L", "company": "Lupin", "salt": "montelukast"},
    {"brand": "Allegra", "company": "Sanofi", "salt": "fexofenadine"},
    {"brand": "Cetzine", "company": "GSK", "salt": "cetirizine"},
    {"brand": "Okacet", "company": "Cipla", "salt": "cetirizine"},
    {"brand": "1-AL / Leczine", "company": "FDC / Alkem", "salt": "levocetirizine"},
    {"brand": "Stamlo", "company": "Dr. Reddy's", "salt": "amlodipine"},
    {"brand": "Amlokind", "company": "Mankind", "salt": "amlodipine"},
    {"brand": "Cilacar", "company": "J.B. Chemicals", "salt": "cilnidipine"},
    {"brand": "Ecosprin", "company": "USV", "salt": "aspirin"},
    {"brand": "Clopilet", "company": "Sun Pharma", "salt": "clopidogrel"},
    {"brand": "Deplatt", "company": "Torrent", "salt": "clopidogrel"},
    {"brand": "Forxiga", "company": "AstraZeneca", "salt": "dapagliflozin"},
    {"brand": "Udapa", "company": "Abbott", "salt": "dapagliflozin"},
    {"brand": "Januvia", "company": "MSD", "salt": "sitagliptin"},
    {"brand": "Galvus", "company": "Novartis", "salt": "vildagliptin"},
    {"brand": "Zomelis", "company": "Novartis / Abbott", "salt": "vildagliptin"},
    {"brand": "Zifi", "company": "FDC", "salt": "cefixime"},
    {"brand": "Taxim-O", "company": "Alkem", "salt": "cefixime"},
    {"brand": "Shelcal", "company": "Torrent", "salt": "calcium"},
    {"brand": "Combiflam", "company": "Sanofi", "salt": "ibuprofen"},
    {"brand": "Zerodol", "company": "Ipca", "salt": "aceclofenac"},
    {"brand": "Hifenac", "company": "Intas", "salt": "aceclofenac"},
    {"brand": "Voveran", "company": "Novartis", "salt": "diclofenac"},
    {"brand": "Nexito", "company": "Sun Pharma", "salt": "escitalopram"},
    {"brand": "Restyl", "company": "Cipla", "salt": "alprazolam"},
    {"brand": "Daxid / Serlift", "company": "Pfizer / Ranbaxy", "salt": "sertraline"},
    {"brand": "Gabantin", "company": "Sun Pharma", "salt": "gabapentin"},
    {"brand": "Pregalin", "company": "Torrent", "salt": "pregabalin"},
    {"brand": "Urimax", "company": "Cipla", "salt": "tamsulosin"},
    {"brand": "Dytor", "company": "Cipla", "salt": "torasemide"},
    {"brand": "Cardace", "company": "Sanofi", "salt": "ramipril"},
    {"brand": "Losar", "company": "Unichem", "salt": "losartan"},
    {"brand": "Olmesar", "company": "Macleods", "salt": "olmesartan"},
    {"brand": "Metpure XL / Betaloc", "company": "Emcure / AstraZeneca", "salt": "metoprolol"},
]

_NUM_RE = re.compile(r"(\d+(?:\.\d+)?)")

SURGICAL_KEYWORDS = (
    "syringe", "needle", "glove", "bandage", "gauze", "cotton", "catheter",
    "feeding tube", "surgical", "mask", "cannula", "suture", "dressing",
    "urine bag", "scalpel", "blade", "drape", "cap ", "apron", "condom",
)
NUTRA_KEYWORDS = (
    "malt", "protein", "nutritional", "energy drink", "ors", "electrolyte",
    "supplement", "whey", "glucose", "milk", "biscuit", "food",
)
INJECTABLE_KEYWORDS = (
    "injection", "inj.", "inj ", "vaccine", "ampoule", "vial", "infusion",
    "i.v.", "iv ", "intramuscular", "intravenous",
)


def _parse_price(val: Any) -> float | None:
    if isinstance(val, (int, float)):
        return float(val) if val > 0 else None
    m = _NUM_RE.search(str(val or "").replace(",", ""))
    if not m:
        return None
    num = float(m.group(1))
    return num if num > 0 else None


def parse_unit_price(mrp: float, unit_size: str) -> float | None:
    """Compute approximate per-tablet/capsule/unit price for pack sizes like 10's or 15s."""
    text = unit_size.lower().strip()
    m = re.match(r"^(?:1\s*[x*]\s*)?(\d+)\s*(?:'?s|tab|tabs|tablet|tablets|cap|caps|capsule|capsules)\b", text)
    if not m:
        return None
    count = int(m.group(1))
    if count <= 1:
        return None
    return round(mrp / count, 2)


def classify_product_category(name: str, group: str) -> str:
    """Split medicines from surgical consumables, nutraceuticals, and injectables."""
    text = f"{name} {group}".lower()
    if "surgical" in group.lower() or any(kw in text for kw in SURGICAL_KEYWORDS):
        return "Surgical & Consumables"
    if "nutraceutical" in group.lower() or any(kw in text for kw in NUTRA_KEYWORDS):
        return "Nutraceuticals & Food"
    if any(kw in text for kw in INJECTABLE_KEYWORDS):
        return "Vaccines & Injectables"
    return "Medicines"


def validate_retail_prices(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Quarantine suspicious retail MRPs (shared across unrelated groups, >95% savings,
    or >5x group median) instead of publishing misleading savings claims.
    """
    price_groups: dict[float, set[str]] = defaultdict(set)
    group_prices: dict[str, list[float]] = defaultdict(list)

    for r in rows:
        rp = r.get("_raw_retail")
        grp = r["GroupName"]
        if rp is not None:
            price_groups[round(rp, 2)].add(grp)
            group_prices[grp].append(rp)

    group_medians: dict[str, float] = {
        grp: statistics.median(vals)
        for grp, vals in group_prices.items()
        if len(vals) >= 5
    }

    for r in rows:
        rp = r.pop("_raw_retail", None)
        mrp = r["MRP_INR"]
        grp = r["GroupName"]
        flags: list[str] = []

        if rp is None:
            r["Retail_Status"] = "no_retail_data"
            r["Validated_Retail_MRP_INR"] = None
            r["Validated_Savings_Pct"] = None
            r["Validation_Flags"] = ""
            continue

        if rp <= mrp:
            flags.append("retail_not_higher_than_mrp")
        if len(price_groups.get(round(rp, 2), set())) > 2:
            flags.append("duplicate_retail_across_groups")
        raw_savings_pct = ((rp - mrp) / rp) * 100.0 if rp > 0 else 0.0
        if raw_savings_pct > 95.0:
            flags.append("extreme_savings_gt_95pct")
        med = group_medians.get(grp)
        if med and rp > (med * 5.0):
            flags.append("group_median_outlier_gt_5x")

        if flags:
            r["Retail_Status"] = "quarantined"
            r["Validated_Retail_MRP_INR"] = None
            r["Validated_Savings_Pct"] = None
            r["Validation_Flags"] = "; ".join(flags)
        else:
            r["Retail_Status"] = "under_audit_passed_gates"
            r["Validated_Retail_MRP_INR"] = round(rp, 2)
            r["Validated_Savings_Pct"] = round(raw_savings_pct, 1)
            r["Validation_Flags"] = ""

    return rows


def normalize_catalog(raw_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen_codes: set[str] = set()
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        code = str(item.get("DrugCode") or "").strip()
        name = re.sub(r"\s+", " ", str(item.get("GenericName") or "")).strip()
        mrp = _parse_price(item.get("MRP"))
        if not code or not name or mrp is None or code in seen_codes:
            continue
        seen_codes.add(code)
        group = re.sub(r"\s+", " ", str(item.get("GroupName") or "General")).strip()
        unit = re.sub(r"\s+", " ", str(item.get("UnitSize") or "")).strip()
        rows.append(
            {
                "DrugCode": code,
                "GenericName": name,
                "ProductCategory": classify_product_category(name, group),
                "GroupName": group,
                "UnitSize": unit,
                "MRP_INR": round(mrp, 2),
                "UnitPrice_INR": parse_unit_price(round(mrp, 2), unit),
                "_raw_retail": _parse_price(item.get("comparePrice")),
            }
        )

    validate_retail_prices(rows)
    rows.sort(key=lambda r: (r["ProductCategory"], r["GenericName"], r["DrugCode"]))
    return rows


def detect_mrp_changes(
    current_rows: list[dict[str, Any]],
    prev_history: dict[str, Any],
    synced_at: str,
) -> dict[str, Any]:
    """Compare current Jan Aushadhi MRPs against prior sync to log price changes."""
    prev_prices: dict[str, float] = prev_history.get("latest_mrp_by_code", {})
    changes: list[dict[str, Any]] = prev_history.get("recent_changes", [])
    new_changes: list[dict[str, Any]] = []

    for r in current_rows:
        code = r["DrugCode"]
        cur_mrp = r["MRP_INR"]
        if code in prev_prices and prev_prices[code] != cur_mrp:
            new_changes.append(
                {
                    "synced_at": synced_at,
                    "DrugCode": code,
                    "GenericName": r["GenericName"],
                    "old_mrp": prev_prices[code],
                    "new_mrp": cur_mrp,
                }
            )

    updated_prices = {r["DrugCode"]: r["MRP_INR"] for r in current_rows}
    combined_changes = (new_changes + changes)[:200]
    return {
        "last_synced": synced_at,
        "tracked_codes": len(updated_prices),
        "changes_detected_last_run": len(new_changes),
        "recent_changes": combined_changes,
        "latest_mrp_by_code": updated_prices,
    }


def fetch_catalog(url: str = CATALOG_URL, timeout: int = 25) -> list[dict[str, Any]]:
    req = urllib.request.Request(url, headers={"User-Agent": "JanAushadhi-Price-Radar/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not isinstance(data, list):
        raise ValueError("Expected JSON list from catalog source")
    return data


def update_readme(rows: list[dict[str, Any]], synced_at: str, history: dict[str, Any]) -> None:
    if not README_PATH.exists():
        return
    text = README_PATH.read_text(encoding="utf-8")
    start, end = "<!-- CATALOG:START -->", "<!-- CATALOG:END -->"
    if start not in text or end not in text:
        return

    quarantined = sum(1 for r in rows if r["Retail_Status"] == "quarantined")
    passed = sum(1 for r in rows if r["Retail_Status"] == "under_audit_passed_gates")
    meds = [r for r in rows if r["ProductCategory"] == "Medicines"]

    lines = [
        f"_Last synced: `{synced_at}` | Total products: **{len(rows)}** | Medicines: **{len(meds)}** | Retail comparisons quarantined by CI gates: **{quarantined}** | Passed automated gates (pending human audit): **{passed}** | MRP changes last run: **{history.get('changes_detected_last_run', 0)}**_",
        "",
        "| Drug Code | Generic Name | Category | Unit Size | Official Jan Aushadhi MRP |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in meds[:15]:
        name = r["GenericName"].replace("|", "\\|")
        lines.append(
            f"| `{r['DrugCode']}` | {name} | {r['ProductCategory']} | {r['UnitSize']} | ₹{r['MRP_INR']:.2f} |"
        )

    block = f"{start}\n" + "\n".join(lines) + f"\n{end}"
    README_PATH.write_text(text.split(start, 1)[0] + block + text.split(end, 1)[1], encoding="utf-8")


def write_outputs(rows: list[dict[str, Any]], synced_at: str) -> dict[str, Any]:
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    prev_history: dict[str, Any] = {}
    if HISTORY_PATH.exists():
        try:
            prev_history = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            prev_history = {}

    history = detect_mrp_changes(rows, prev_history, synced_at)
    HISTORY_PATH.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")

    payload = {
        "synced_at": synced_at,
        "source": CATALOG_URL,
        "retail_comparison_notice": "Retail comparison values from upstream community JSON are quarantined when failing outlier/duplication gates and remain under audit.",
        "count": len(rows),
        "quarantined_count": sum(1 for r in rows if r["Retail_Status"] == "quarantined"),
        "passed_gates_count": sum(1 for r in rows if r["Retail_Status"] == "under_audit_passed_gates"),
        "changes_detected_last_run": history["changes_detected_last_run"],
        "brand_aliases": BRAND_ALIASES,
        "medicines": rows,
    }
    JSON_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    update_readme(rows, synced_at, history)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    raw = fetch_catalog()
    rows = normalize_catalog(raw)
    synced_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if not args.dry_run:
        info = write_outputs(rows, synced_at)
        print(
            f"Synced {info['count']} Jan Aushadhi items "
            f"(quarantined {info['quarantined_count']} retail outliers, "
            f"{info['passed_gates_count']} passed automated gates)"
        )
    else:
        print(f"Dry-run normalized {len(rows)} items")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

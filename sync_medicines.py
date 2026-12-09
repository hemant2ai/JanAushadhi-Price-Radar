"""Sync PMBJP Jan Aushadhi generic medicine catalog, compute savings vs retail MRP, and export JSON/CSV/README."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any
import urllib.request

ROOT = Path(__file__).resolve().parent
CATALOG_URL = "https://raw.githubusercontent.com/Achyutem/JanAushadhi/main/ProductList.json"
CSV_PATH = ROOT / "jan_aushadhi_catalog.csv"
JSON_PATH = ROOT / "data" / "medicines.json"
README_PATH = ROOT / "README.md"

FIELDNAMES = [
    "DrugCode",
    "GenericName",
    "GroupName",
    "UnitSize",
    "MRP_INR",
    "Retail_MRP_INR",
    "Savings_INR",
    "Savings_Pct",
    "CompareUnit",
]

_NUM_RE = re.compile(r"(\d+(?:\.\d+)?)")


def _parse_price(val: Any) -> float | None:
    if isinstance(val, (int, float)):
        return float(val) if val > 0 else None
    m = _NUM_RE.search(str(val or "").replace(",", ""))
    if not m:
        return None
    num = float(m.group(1))
    return num if num > 0 else None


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
        retail = _parse_price(item.get("comparePrice"))
        savings_inr = round(retail - mrp, 2) if retail and retail > mrp else 0.0
        savings_pct = round((savings_inr / retail) * 100.0, 1) if retail and savings_inr > 0 else 0.0
        rows.append(
            {
                "DrugCode": code,
                "GenericName": name,
                "GroupName": str(item.get("GroupName") or "General").strip(),
                "UnitSize": str(item.get("UnitSize") or "").strip(),
                "MRP_INR": round(mrp, 2),
                "Retail_MRP_INR": round(retail, 2) if retail else "",
                "Savings_INR": savings_inr if savings_inr > 0 else "",
                "Savings_Pct": savings_pct if savings_pct > 0 else "",
                "CompareUnit": str(item.get("compareQuant") or "").strip(),
            }
        )
    rows.sort(key=lambda r: (float(r["Savings_Pct"] or 0), -float(r["MRP_INR"])), reverse=True)
    return rows


def fetch_catalog(url: str = CATALOG_URL, timeout: int = 15) -> list[dict[str, Any]]:
    req = urllib.request.Request(url, headers={"User-Agent": "JanAushadhi-Price-Radar/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    return data if isinstance(data, list) else []


def update_readme(rows: list[dict[str, Any]], payload: dict[str, Any], readme_path: Path = README_PATH) -> None:
    if not readme_path.exists():
        return
    txt = readme_path.read_text(encoding="utf-8")
    stats = (
        f"- **Last Synced:** `{payload['generated_at']}`\n"
        f"- **Official PMBJP Generics:** `{payload['total_medicines']}` medicines (`{payload['with_retail_comparison']}` with retail price comparisons)\n"
        f"- **Average Savings vs Retail:** `{payload['avg_savings_pct']}%` across compared salts\n"
        f"- **Therapeutic Groups:** `{len(payload['groups'])}`"
    )
    txt = re.sub(
        r"<!-- STATS:START -->.*?<!-- STATS:END -->",
        f"<!-- STATS:START -->\n{stats}\n<!-- STATS:END -->",
        txt,
        flags=re.S,
    )
    top_lines = [
        "| Drug Code | Generic Salt & Strength | Group | Unit | Jan Aushadhi MRP | Retail MRP | Savings |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows[:20]:
        top_lines.append(
            f"| `{r['DrugCode']}` | {r['GenericName']} | {r['GroupName']} | {r['UnitSize']} | ₹{r['MRP_INR']} | ₹{r['Retail_MRP_INR']} | **{r['Savings_Pct']}%** |"
        )
    txt = re.sub(
        r"<!-- TOP:START -->.*?<!-- TOP:END -->",
        f"<!-- TOP:START -->\n" + "\n".join(top_lines) + "\n<!-- TOP:END -->",
        txt,
        flags=re.S,
    )
    readme_path.write_text(txt, encoding="utf-8")


def run_sync(*, raw_items: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    items = raw_items if raw_items is not None else fetch_catalog()
    rows = normalize_catalog(items)
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        w.writeheader()
        w.writerows(rows)

    compared = [r for r in rows if r["Savings_Pct"] != ""]
    avg_sav = round(sum(float(r["Savings_Pct"]) for r in compared) / max(1, len(compared)), 1)
    groups = sorted({r["GroupName"] for r in rows if r["GroupName"]})
    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_medicines": len(rows),
        "with_retail_comparison": len(compared),
        "avg_savings_pct": avg_sav,
        "groups": groups,
        "medicines": rows,
    }
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    update_readme(rows, payload)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Jan Aushadhi medicine price catalog.")
    parser.parse_args()
    res = run_sync()
    print(f"Synced {res['total_medicines']} Jan Aushadhi generics ({res['with_retail_comparison']} compared, avg savings {res['avg_savings_pct']}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

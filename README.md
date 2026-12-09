# JanAushadhi-Price-Radar

[![CI](https://github.com/hemant2ai/JanAushadhi-Price-Radar/actions/workflows/ci.yml/badge.svg)](https://github.com/hemant2ai/JanAushadhi-Price-Radar/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Why Use This Instead of the Official PDF or ChatGPT?

Indian prescriptions list **brand names** (`Petril`, `Dolo`, `Telma`, `Pan-D`), while Jan Aushadhi Kendras stock by **generic salt** (`Clonazepam`, `Paracetamol`, `Telmisartan`, `Pantoprazole`) and **PMBJP Drug Code**. This tool maps common Indian brands and manufacturers to their generic salts, normalizes **per-tablet/unit prices**, lets you build a **Monthly Kendra Basket with Drug Codes**, and **quarantines unverified retail price outliers** instead of showing misleading savings numbers.

> **Known Limits, Audit Status & Disclaimer (Read Before Use)**
> - **Unofficial & Not Medical Advice**: This project is not affiliated with PMBI / Department of Pharmaceuticals, Govt. of India. Consult a qualified doctor or pharmacist before substituting any medicine, and verify stock availability at a physical Jan Aushadhi Kendra.
> - **Retail Price Comparisons Quarantined**: Upstream community `comparePrice` values contain duplicate retail MRPs across unrelated products and extreme outliers. Automated CI gates quarantine any retail price shared across `>2` unrelated therapeutic groups, implying `>95%` savings, or exceeding `5×` its group median. Retail savings claims are paused (`under validation`) until a 50-row manual audit achieves `<5%` error rate.
> - **Category Separation**: Products are split into `Medicines`, `Surgical & Consumables`, `Nutraceuticals & Food`, and `Vaccines & Injectables` so non-medicines are never ranked alongside oral generics.

## Data & Methodology

- **Source**: Community-mirrored PMBJP catalog (`Achyutem/JanAushadhi` `ProductList.json`).
- **Change Detection**: `data/history.json` tracks `DrugCode -> MRP_INR` across syncs and logs MRP changes.
- **CI Quality Gates**: `tests/test_medicines.py` enforces duplicate-retail-price quarantine, `>95%` outlier quarantine, `>5×` group-median quarantine, and category splitting on every run.

## Live Catalog Snapshot (Medicines)

<!-- CATALOG:START -->
_Last synced: `2026-12-09T17:45:44Z` | Total products: **2060** | Medicines: **1475** | Retail comparisons quarantined by CI gates: **1394** | Passed automated gates (pending human audit): **632** | MRP changes last run: **0**_

| Drug Code | Generic Name | Category | Unit Size | Official Jan Aushadhi MRP |
| :--- | :--- | :--- | :--- | :--- |
| `2250` | Abacavir 600mg and Lamivudine 300mg Tablets | Medicines | 30's Bottle | ₹925.00 |
| `2249` | Abacavir 600mg, Dolutegravir 50mg and Lamivudine 300mg Tablets | Medicines | 30's Bottle | ₹2900.00 |
| `2284` | Acamprosate Calcium Tablets 333mg | Medicines | 6's | ₹50.00 |
| `2224` | Acarbose 50mg and Metformin Hydrochloride 500mg Tablets | Medicines | 10's | ₹83.00 |
| `1488` | Acarbose Tablets IP 25 mg | Medicines | 10's | ₹40.00 |
| `369` | Acarbose Tablets IP 50 mg | Medicines | 10's | ₹62.00 |
| `2121` | Acebrophylline (sustained-release) 200mg, Montelukast 10mg and Fexofenadine 120mg Tablets | Medicines | 10's | ₹60.00 |
| `1489` | Acebrophylline 100mg and Acetylcysteine 600mg Tablets | Medicines | 10's | ₹60.00 |
| `1255` | Acebrophylline 200mg (Sustained Release) and Montelukast 10mg Tablets | Medicines | 10's | ₹55.00 |
| `541` | Acebrophylline Capsules 100 mg | Medicines | 10's | ₹22.00 |
| `1490` | Acebrophylline Sustained Release Tablets 200 mg | Medicines | 10's | ₹30.00 |
| `1996` | Aceclofenac 100Mg, Paracetamol 325Mg And Trypsin-Chymotrypsin 150000Au Tablets | Medicines | 10's | ₹40.00 |
| `1` | Aceclofenac 100mg and Paracetamol 325mg Tablets | Medicines | 10's | ₹10.00 |
| `637` | Aceclofenac 100mg, Paracetamol 325mg and Chlorzoxazone 250mg Tablets | Medicines | 10's | ₹16.00 |
| `512` | Aceclofenac 100mg, Paracetamol 325mg and Serratiopeptidase 15mg Tablets | Medicines | 10's | ₹19.00 |
<!-- CATALOG:END -->

## Local Usage

```bash
python sync_medicines.py
python -m unittest discover -s tests -v
```

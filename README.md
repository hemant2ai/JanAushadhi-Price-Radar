# JanAushadhi Price Radar

> **Live Web Portal:** Launch `index.html` or enable GitHub Pages to search 2,400+ official PMBJP generic salts vs. retail MRP.

An open-source, zero-login price transparency radar for **Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP)** generic medicines — comparing official Jan Aushadhi MRPs against branded retail prices so Indian households can check salt-equivalent savings without commercial pharmacy bias.

> **Medical Disclaimer:** This repository is strictly for **price transparency and educational reference**. Never substitute or alter a prescribed medicine without consulting a licensed doctor or pharmacist.

---

## Live Snapshot

<!-- STATS:START -->
- **Last Synced:** `2026-12-09T17:17:50Z`
- **Official PMBJP Generics:** `2060` medicines (`1770` with retail price comparisons)
- **Average Savings vs Retail:** `72.0%` across compared salts
- **Therapeutic Groups:** `62`
<!-- STATS:END -->

---

## Top Savings Snapshot

<!-- TOP:START -->
| Drug Code | Generic Salt & Strength | Group | Unit | Jan Aushadhi MRP | Retail MRP | Savings |
| --- | --- | --- | --- | --- | --- | --- |
| `2248` | Janaushadhi Poshan (Malt based food with Cocoa, 30gm) | Nutraceuticals | 30g Sachet | ₹10.0 | ₹44839.0 | **100.0%** |
| `6009` | Surgical Cap, Disposable(for Surgeons/Nurses) | Surgical & Medical Consumables | 1's | ₹2.0 | ₹1149.0 | **99.8%** |
| `359` | Tetanus Vaccine IP | Vaccines | 0.5 ml Ampoule | ₹6.5 | ₹3248.0 | **99.8%** |
| `2093` | Metoprolol Succinate (extended release) 50mg and Cilnidipine 10mg Tablets | Cardiovascular System (CVS) | 10's | ₹23.0 | ₹12846.0 | **99.8%** |
| `5009` | Janaushadhi Suraksha (Adhesive Bandages Washproof) | Surgical & Medical Consumables | 1's | ₹1.0 | ₹353.0 | **99.7%** |
| `790` | Aspirin Enteric Coated Tablets IP 75mg | Cardiovascular System (CVS) | 14's | ₹3.0 | ₹954.0 | **99.7%** |
| `709` | Piroxicam with bezyl alcohol Injection 20 mg | Analgesic/Antipyretic/Anti-Inflammatory | 1 ml | ₹6.0 | ₹1862.0 | **99.7%** |
| `6030` | Sterile Disposable Perfusion set with airway and needle adult use 150cm long smooth kink resist | Surgical & Medical Consumables | 1's | ₹13.0 | ₹4200.0 | **99.7%** |
| `5097` | Alcohol Swab (Spirit Swab) | Surgical & Medical Consumables | 1's | ₹1.0 | ₹260.0 | **99.6%** |
| `5010` | Syringe 2 ml with needle 24G | Surgical & Medical Consumables | 1's | ₹2.5 | ₹590.0 | **99.6%** |
| `109` | Vancomycin Hydrochloride for Intravenous Infusion IP 500 mg | Antibiotics | Vial & Wfi | ₹135.0 | ₹34902.0 | **99.6%** |
| `5011` | Syringe 5 ml with needle 24G | Surgical & Medical Consumables | 1's | ₹3.0 | ₹590.0 | **99.5%** |
| `8178` | Surgical Cap | Surgical & Medical Consumables | 1's | ₹3.0 | ₹590.0 | **99.5%** |
| `6006` | Rubber Examination Gloves, Non-sterile (Small) | Surgical & Medical Consumables | 1's | ₹3.5 | ₹695.0 | **99.5%** |
| `513` | Piroxicam Capsules IP 20 mg | Analgesic/Antipyretic/Anti-Inflammatory | 10's | ₹9.0 | ₹1862.0 | **99.5%** |
| `207` | Omeprazole Gastro-resistant Capsules IP 20 mg | Gastrointestinal (GIT) | 10's | ₹9.9 | ₹1862.0 | **99.5%** |
| `6027` | Infant Feeding Tube, Sterile Size-10 Fg, length 50 cm) | Surgical & Medical Consumables | 1's | ₹10.0 | ₹1995.0 | **99.5%** |
| `6028` | Infant Feeding Tube, Sterile Size-8 Fg, length 50 cm) | Surgical & Medical Consumables | 1's | ₹10.0 | ₹1995.0 | **99.5%** |
| `6029` | Infant Feeding Tube, Sterile Size-5 Fg, length 50 cm) | Surgical & Medical Consumables | 1's | ₹10.0 | ₹1995.0 | **99.5%** |
| `2615` | Norethisterone Acetate Controlled Release Tablets 10mg | Gynaecology | 10's | ₹27.0 | ₹5500.0 | **99.5%** |
<!-- TOP:END -->

---

## Quickstart
```bash
python sync_medicines.py
python -m unittest discover -s tests -v
```

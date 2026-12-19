"""Generate SYNTHETIC source records that mirror the VCL case's evidence problems.
No real company or personal data. Run:  python data/generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).parent
SITES = ["Pune", "Chennai", "Noida"]
QUARTERS = ["2025-Q1", "2025-Q2", "2025-Q3", "2025-Q4"]
SCALE = {"Pune": 1.0, "Chennai": 0.55, "Noida": 0.18}

rows = []
n = {"W": 0, "E": 0, "X": 0, "H": 0, "T": 0, "S": 0}


def add(prefix, site, activity, doc, period, by, ver, vtype, value, unit, indicator):
    n[prefix] += 1
    rows.append(dict(record_id=f"{prefix}-{n[prefix]:03d}", site=site, indicator=indicator,
                     activity=activity, source_document=doc, period=period,
                     entered_by=by, verified_by=ver, value_type=vtype,
                     value=round(float(value), 1), unit=unit))


for site in SITES:
    s = SCALE[site]
    for q in QUARTERS:
        # WATER: tanker invoices (scanned, often unverified) + network meter
        add("W", site, "Estate network meter", f"Meter WM-{site[:2].upper()}-01", q, "Facilities",
            "EHS", "Actual", rng.normal(9500, 500) * s, "m3", "Water withdrawal")
        if site == "Pune":
            hi = q in ("2025-Q2", "2025-Q3")  # dry-season shortages
            for k in range(2):
                add("W", site, "Tanker delivery", f"Invoice T-{q[-2:]}{k+1} (scanned)", q, "Facilities",
                    "" if rng.random() < 0.55 else "EHS", "Actual",
                    rng.normal(1500 if hi else 500, 120), "m3", "Water withdrawal")
        # ENERGY: ~20% estimates, Pune meter issues
        for m in range(2):
            est = (site == "Pune" and q in ("2025-Q2", "2025-Q3") and m == 1) or rng.random() < 0.12
            add("E", site, "Electricity", f"Meter M-{site[:2].upper()}-{m+1:02d}", q, "Facilities",
                "Finance" if rng.random() > 0.15 else "", "Estimate" if est else "Actual",
                rng.normal(310000, 15000) * s, "kWh", "Electricity")
        # DIESEL (generators; records held separately by each site)
        add("E", site, "Diesel generator", "Site fuel register", q, "Site Admin",
            "" if rng.random() < 0.6 else "Finance", "Actual" if rng.random() > 0.3 else "Estimate",
            rng.normal(4200, 600) * s, "litres", "Diesel use")
        # WASTE: hazardous residues awaiting collection
        add("X", site, "Hazardous residue stored", "Waste log / manifest", q, "EHS",
            "EHS Manager" if rng.random() > 0.3 else "", "Actual", rng.normal(14, 3) * s, "tonnes",
            "Waste awaiting collection")
        # GRIEVANCES (Chennai channel ineffective)
        add("H", site, "Contractor grievance", "Grievance log", q, "HR",
            "" if site == "Chennai" else "Internal Audit", "Actual" if site != "Chennai" else "Estimate",
            rng.integers(0 if site == "Chennai" else 2, 4 if site == "Chennai" else 9), "count",
            "Grievances logged")
        # TRAINING completion (contractors rotate, duplicates)
        add("T", site, "Safety briefing completion", "Training register", q, "Contractor / HR",
            "" if rng.random() < 0.5 else "Quality", "Actual" if rng.random() > 0.25 else "Estimate",
            rng.normal(78 if site == "Pune" else 85, 5), "%", "Safety briefing completion")
        # SUPPLIER coverage (% of spend assessed with documented basis)
        add("S", site, "Supplier assessment", "Scorecard + visit note", q, "Procurement",
            "ESG owner" if rng.random() > 0.5 else "", "Actual" if rng.random() > 0.2 else "Estimate",
            rng.normal(34 + QUARTERS.index(q) * 4, 4), "%", "Supplier coverage (% spend)")

df = pd.DataFrame(rows)
df.to_csv(OUT / "source_records.csv", index=False)
print(f"Wrote {len(df)} records -> {OUT/'source_records.csv'}")

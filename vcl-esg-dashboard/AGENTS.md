# AGENTS.md — VCL ESG Traceability Dashboard (Group 1)
Streamlit dashboard for Vardhan Circuits Limited. Every indicator must be traceable to source records.
Never show a number without its quality flag (Actual/Estimate share, verifier).
## Layers (do not collapse)
1. data/source_records.csv — one row per source document.
2. src/traceability.py — indicator -> record_ids, actual_share, verified_by, quality_flag.
3. app.py — UI; every card has a badge and an expandable evidence trail.
## Domain rules
- Water: Pune supply unpredictable; tanker invoices scanned; flag estimates.
- Energy: never hide estimate share.
- Grievances: show channel status, not just counts (Chennai channel ineffective).
- Suppliers: show coverage % of spend, not yes/no.
## Conventions
pandas + Plotly; no hard-coded numbers in charts; every indicator has quality_flag; simulation inputs are labelled assumptions.

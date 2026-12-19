"""Evidence chain: indicator -> record IDs -> actual/estimate share -> verifier."""
import pandas as pd

# How each indicator aggregates across records
AGG = {
    "Water withdrawal": "sum", "Electricity": "sum", "Diesel use": "sum",
    "Waste awaiting collection": "sum", "Grievances logged": "sum",
    "Safety briefing completion": "mean", "Supplier coverage (% spend)": "mean",
}


def get_indicator(records: pd.DataFrame, indicator: str, period: str, site: str = "All sites") -> dict:
    s = records[(records["indicator"] == indicator) & (records["period"] == period)]
    if site != "All sites":
        s = s[s["site"] == site]
    if s.empty:
        return dict(value=None, unit="", record_ids=[], actual_share=0.0, verified_share=0.0,
                    verified_by=[], quality_flag="No data", level="bad", evidence=s)

    agg = AGG.get(indicator, "sum")
    value = s["value"].sum() if agg == "sum" else s["value"].mean()
    weights = s["value"].abs() if agg == "sum" else pd.Series(1, index=s.index)
    actual_share = weights[s["value_type"] == "Actual"].sum() / weights.sum() if weights.sum() else 0
    verified_mask = s["verified_by"] != "Unverified"
    verified_share = verified_mask.mean()
    verifiers = sorted(set(s.loc[verified_mask, "verified_by"]))
    est = 1 - actual_share

    if actual_share == 1 and verified_share == 1:
        flag, level = "Traceable", "good"
    elif actual_share >= 0.8 and verified_share >= 0.5:
        flag, level = f"Estimate share {est:.0%}", "warn"
    else:
        flag, level = f"Low traceability · estimate {est:.0%} · verified {verified_share:.0%}", "bad"

    return dict(value=round(float(value), 1), unit=s["unit"].iloc[0], record_ids=s["record_id"].tolist(),
                actual_share=round(float(actual_share), 3), verified_share=round(float(verified_share), 3),
                verified_by=verifiers, quality_flag=flag, level=level, evidence=s)


def assurance_table(records: pd.DataFrame, period: str, threshold: float = 0.2) -> pd.DataFrame:
    rows = []
    for ind in AGG:
        for site in ["Pune", "Chennai", "Noida"]:
            g = get_indicator(records, ind, period, site)
            if g["value"] is None:
                continue
            checks = {
                "Has Actual record": g["actual_share"] > 0,
                "Source doc linked": bool(g["evidence"]["source_document"].str.len().min() > 0),
                "Verifier named": g["verified_share"] == 1,
                f"Estimate < {threshold:.0%}": (1 - g["actual_share"]) < threshold,
            }
            ready = all(checks.values())
            gap = [k for k, v in checks.items() if not v]
            rows.append({"Indicator": ind, "Site": site, "Records": len(g["record_ids"]),
                         "Actual share": g["actual_share"], "Verified share": g["verified_share"],
                         "Ready for limited assurance?": "Yes" if ready else "No",
                         "Gaps to close": ", ".join(gap) if gap else "—"})
    return pd.DataFrame(rows)

import pandas as pd
import streamlit as st

from src import charts
from src.data_loader import load_records
from src.simulation import PRESETS, Scenario, monte_carlo, run
from src.traceability import assurance_table, get_indicator

st.set_page_config(page_title="VCL ESG Traceability & Resilience", page_icon="🏭", layout="wide")

st.markdown("""
<style>
.hero{padding:28px 32px;border-radius:18px;margin-bottom:18px;color:white;position:relative;overflow:hidden;
 background:linear-gradient(120deg,#0EA5E9,#6366F1,#8B5CF6,#EC4899,#0EA5E9);background-size:300% 300%;
 animation:flow 12s ease infinite}
@keyframes flow{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes pulse{0%,100%{box-shadow:0 0 0 0 rgba(244,63,94,.55)}50%{box-shadow:0 0 0 8px rgba(244,63,94,0)}}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
.hero:after{content:"";position:absolute;right:-40px;top:-40px;width:200px;height:200px;border-radius:50%;
 background:rgba(255,255,255,.12);animation:float 5s ease-in-out infinite}
.team{margin-top:14px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.gname{font-weight:700;background:rgba(255,255,255,.95);color:#4338CA;padding:4px 14px;border-radius:999px}
.chip{background:rgba(255,255,255,.18);backdrop-filter:blur(4px);padding:4px 12px;border-radius:999px;font-size:.85rem;
 transition:transform .2s}.chip:hover{transform:translateY(-3px) scale(1.05)}
.hero h1{margin:0;font-size:2rem}.hero p{margin:6px 0 0;opacity:.92}
.card{animation:up .6s ease both;transition:transform .25s,border-color .25s;background:#111A2E;border:1px solid rgba(255,255,255,.08);border-radius:16px;padding:16px 18px;height:100%}
.card h4{margin:0 0 4px;font-size:.85rem;color:#94A3B8;font-weight:600;letter-spacing:.04em;text-transform:uppercase}
.big{font-size:1.9rem;font-weight:700;margin:2px 0 8px}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:.75rem;font-weight:600}
.good{background:rgba(45,212,191,.15);color:#2DD4BF}.warn{background:rgba(245,158,11,.15);color:#F59E0B}
.card:hover{transform:translateY(-4px);border-color:#38BDF8}
.bad{background:rgba(244,63,94,.15);color:#F43F5E;animation:pulse 2s infinite}
.small{color:#94A3B8;font-size:.78rem;margin-top:6px}
</style>""", unsafe_allow_html=True)

records = load_records()

st.markdown("""<div class="hero"><h1>🏭 Vardhan Circuits Limited — Evidence & Resilience Dashboard</h1>
<p>Every number shows its source records, whether it is Actual or Estimate, and who verified it.
Data is <b>synthetic</b> and built to reproduce the evidence gaps in the case.</p>
<div class="team"><span class="gname">👥 Group 1</span><span class="chip">Nancy</span><span class="chip">Ritesh</span>
<span class="chip">Saqib</span><span class="chip">Syed Nabeel Hussain</span></div></div>""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Filters")
    period = st.selectbox("Reporting period", sorted(records["period"].unique()), index=1)
    site = st.selectbox("Site", ["All sites", "Pune", "Chennai", "Noida"])
    st.caption("Scores, volumes and scenario inputs are illustrative assumptions, not VCL facts.")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🗺️ Issue map", "📊 Evidence dashboard", "🌊 Stress-test simulation",
                                        "✅ Assurance readiness", "🛠️ Customise with AI"])

# ---------------------------------------------------------------- TAB 1
with tab1:
    st.subheader("Double-materiality issue map")
    st.caption("Bubble size = earliest-attention priority (impact + financial + weak evidence). "
               "Scores are the team's assumed reading of the case — edit them in src/charts.py.")
    c1, c2 = st.columns([2.2, 1])
    c1.plotly_chart(charts.issue_matrix(), width="stretch")
    top = charts.ISSUES.sort_values("Priority", ascending=False).head(5).reset_index(drop=True)
    with c2:
        st.markdown("##### Five matters for earliest attention")
        for i, r in top.iterrows():
            st.markdown(f"""<div class="card" style="margin-bottom:8px;padding:10px 14px">
            <b>{i+1}. {r.Matter}</b><div class="small">Impact {r.Impact} · Financial {r.Financial} ·
            Evidence {r.Evidence}/10 · Priority {r.Priority}</div></div>""", unsafe_allow_html=True)
    st.dataframe(charts.ISSUES.sort_values("Priority", ascending=False), width="stretch", hide_index=True)

# ---------------------------------------------------------------- TAB 2
with tab2:
    def card(col, title, ind, fmt="{:,.0f}"):
        g = get_indicator(records, ind, period, site)
        with col:
            val = "—" if g["value"] is None else fmt.format(g["value"]) + f" <span style='font-size:.9rem'>{g['unit']}</span>"
            st.markdown(f"""<div class="card"><h4>{title}</h4><div class="big">{val}</div>
            <span class="badge {g['level']}">{g['quality_flag']}</span>
            <div class="small">{len(g['record_ids'])} records · verified by: {', '.join(g['verified_by']) or 'nobody'}</div></div>""",
                        unsafe_allow_html=True)
            with st.expander("🔎 Evidence trail"):
                ev = g["evidence"]
                if ev.empty:
                    st.write("No source records.")
                else:
                    st.dataframe(ev[["record_id", "site", "source_document", "entered_by", "verified_by",
                                     "value_type", "value"]], hide_index=True, width="stretch")

    st.subheader("Impact on people & environment")
    a = st.columns(3)
    card(a[0], "Grievances logged", "Grievances logged")
    card(a[1], "Safety briefing completion", "Safety briefing completion", "{:.1f}")
    card(a[2], "Hazardous waste awaiting collection", "Waste awaiting collection", "{:.1f}")
    st.subheader("Dependencies (resources & relationships)")
    b = st.columns(3)
    card(b[0], "Water withdrawal", "Water withdrawal")
    card(b[1], "Electricity", "Electricity")
    card(b[2], "Supplier coverage (% spend)", "Supplier coverage (% spend)", "{:.1f}")
    st.subheader("Financial exposure signals")
    c = st.columns(3)
    card(c[0], "Diesel backup use", "Diesel use")
    for ind, col in [("Water withdrawal", c[1]), ("Electricity", c[2])]:
        col.plotly_chart(charts.quality_bar(records, ind), width="stretch")
    d1, d2 = st.columns(2)
    d1.plotly_chart(charts.trend_line(records, "Water withdrawal"), width="stretch")
    d2.plotly_chart(charts.trend_line(records, "Grievances logged"), width="stretch")
    st.info("Chennai grievances are flagged because the channel itself is weak (unchecked box, outdated phone number): "
            "a low complaint count there is not evidence of low harm.")

# ---------------------------------------------------------------- TAB 3
with tab3:
    st.subheader("Pune resilience stress-test")
    st.caption("Illustrative model: water + power + single-source supplier disruption. All inputs are assumptions.")
    preset = st.radio("Start from a scenario", list(PRESETS), horizontal=True)
    p = PRESETS[preset]
    L, R = st.columns([1, 2.4])
    with L:
        sc = Scenario(
            supply_cut=st.slider("Estate water supply cut", 0, 90, int(p.supply_cut * 100), 5, format="%d%%") / 100,
            disruption_days=st.slider("Disruption days / yr", 0, 120, p.disruption_days),
            tanker_price=st.slider("Tanker price (₹/m³)", 80, 400, int(p.tanker_price), 10),
            tanker_capacity=st.slider("Tanker capacity (m³/day)", 100, 1500, int(p.tanker_capacity), 50),
            reuse_share=st.slider("Treated-water reuse", 0, 60, int(p.reuse_share * 100), 5, format="%d%%") / 100,
            grid_outage_hours=st.slider("Grid outage hours / yr", 0, 200, int(p.grid_outage_hours), 10),
            diesel_cover=st.slider("Diesel generator cover", 0, 100, int(p.diesel_cover * 100), 5, format="%d%%") / 100,
            supplier_delay_days=st.slider("Single-source delay (days)", 0, 45, p.supplier_delay_days),
        )
    r = run(sc)
    with R:
        g = st.columns(3)
        g[0].plotly_chart(charts.gauge(r["days_lost"], "Production days lost", 30), width="stretch")
        g[1].plotly_chart(charts.gauge(r["total_hit"], "Total financial hit (₹ cr)", 120), width="stretch")
        g[2].plotly_chart(charts.gauge(r["unmet_m3_day"], "Unmet water (m³/day)", 600), width="stretch")
        w1, w2 = st.columns(2)
        w1.plotly_chart(charts.waterfall(r), width="stretch")
        w2.plotly_chart(charts.mc_hist(monte_carlo(sc), r["total_hit"]), width="stretch")
    st.plotly_chart(charts.animated_season(sc), width="stretch")
    comp = pd.DataFrame([{"Scenario": k, "Total hit (₹ cr)": round(run(v)["total_hit"], 1)} for k, v in PRESETS.items()])
    st.plotly_chart(charts.preset_compare(comp), width="stretch")
    st.success("Board takeaway: compare 'Severe dry season' with 'With mitigation' to see what water-reuse and "
               "backup-power investment would be worth — the case for the project finance discussed in Ask 5.")

# ---------------------------------------------------------------- TAB 4
with tab4:
    st.subheader("Can another person trace the figure? (Joseph's test)")
    thr = st.slider("Maximum acceptable estimate share", 5, 40, 20, 5, format="%d%%") / 100
    tbl = assurance_table(records, period, thr)
    ready = (tbl["Ready for limited assurance?"] == "Yes").mean()
    m = st.columns(3)
    m[0].metric("Indicator-site pairs tested", len(tbl))
    m[1].metric("Ready for limited assurance", f"{ready:.0%}")
    m[2].metric("Gaps to close", int((tbl["Ready for limited assurance?"] == "No").sum()))
    st.plotly_chart(charts.trace_heatmap(tbl), width="stretch")
    st.dataframe(tbl.style.format({"Actual share": "{:.0%}", "Verified share": "{:.0%}"}),
                 width="stretch", hide_index=True)
    allp = pd.concat([assurance_table(records, q, thr).assign(Period=q) for q in sorted(records["period"].unique())])
    st.plotly_chart(charts.animated_traceability(allp), width="stretch")
    st.download_button("⬇️ Download assurance table (CSV)", tbl.to_csv(index=False), "assurance_readiness.csv")

# ---------------------------------------------------------------- TAB 5
with tab5:
    st.subheader("Customising it with AI")
    st.markdown("""
<div class="card"><h4>1 · Scores</h4>Edit the <code>ISSUES</code> table in <code>src/charts.py</code> to change the issue-map scores.</div><br>
<div class="card"><h4>2 · Scenario assumptions</h4>Edit <code>src/simulation.py</code>, for example water demand per day
(<code>demand_m3_day</code>) or revenue per day (<code>daily_revenue_cr</code>).</div><br>
<div class="card"><h4>3 · AI assistant</h4>In Copilot or Cursor, keep <code>AGENTS.md</code> (included in the project root) so the AI respects the
evidence-chain rules. Then try prompts such as <i>"add a supplier-tier coverage chart"</i> or
<i>"add a Chennai grievance-channel status indicator"</i>.</div><br>
<div class="card"><h4>4 · Deploying</h4>Push the folder to GitHub and deploy on Streamlit Community Cloud, with <code>app.py</code> as the main file.</div>
""", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**Group 1** — Nancy · Ritesh · Saqib · Syed Nabeel Hussain")

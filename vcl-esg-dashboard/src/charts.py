import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

BG = "rgba(0,0,0,0)"
TXT = "#E6EDF7"
GRID = "rgba(255,255,255,0.08)"
C_ACTUAL, C_EST, C_BAD = "#2DD4BF", "#F59E0B", "#F43F5E"
SEQ = ["#38BDF8", "#818CF8", "#2DD4BF", "#F59E0B", "#F43F5E"]


def _style(fig, h=360, title=None):
    fig.update_layout(height=h, paper_bgcolor=BG, plot_bgcolor=BG, font=dict(color=TXT, family="Inter, sans-serif"),
                      margin=dict(l=10, r=10, t=50 if title else 20, b=10), title=title,
                      legend=dict(orientation="h", y=-0.2))
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


# --- Issue map -------------------------------------------------------------------------
ISSUES = pd.DataFrame([
    # name, impact (people/env) 1-10, financial 1-10, evidence strength 1-10, theme  [ASSUMED scores from case reading]
    ("Pune water & community", 8.5, 8.0, 4, "Environment"),
    ("Contract-worker fees & grievance", 9.0, 6.5, 2, "People"),
    ("Contractor safety (conveyor injury)", 8.5, 6.0, 4, "People"),
    ("Supplier visibility beyond Tier 1", 6.5, 8.5, 2, "Value chain"),
    ("Single-source component disruption", 4.0, 9.0, 5, "Value chain"),
    ("Data quality & estimates", 5.0, 8.0, 3, "Governance"),
    ("Residue labelling & waste backlog", 7.0, 5.0, 3, "Environment"),
    ("Power interruptions / diesel", 5.5, 6.5, 3, "Environment"),
    ("Repairability & take-back", 5.0, 7.0, 3, "Circular"),
    ("Brochure claims vs evidence", 3.5, 7.0, 4, "Governance"),
    ("Training-centre outcomes", 5.0, 3.5, 2, "Community"),
    ("Renewable energy & policy shifts", 4.5, 6.0, 5, "Environment"),
], columns=["Matter", "Impact", "Financial", "Evidence", "Theme"])
ISSUES["Priority"] = (ISSUES["Impact"] * 0.5 + ISSUES["Financial"] * 0.5 + (10 - ISSUES["Evidence"]) * 0.3).round(1)


def issue_matrix(df=ISSUES):
    fig = px.scatter(df, x="Financial", y="Impact", size="Priority", color="Theme", text="Matter",
                     color_discrete_sequence=SEQ + ["#A78BFA", "#FB7185"], size_max=38,
                     hover_data={"Evidence": True, "Priority": True})
    fig.update_traces(textposition="top center", textfont=dict(size=10, color=TXT),
                      marker=dict(line=dict(width=1, color="white"), opacity=0.85))
    fig.add_vline(x=6, line_dash="dot", line_color="rgba(255,255,255,0.3)")
    fig.add_hline(y=6, line_dash="dot", line_color="rgba(255,255,255,0.3)")
    for x, y, t in [(9.6, 9.8, "DOUBLE MATERIAL"), (2.4, 9.8, "Impact-led"), (9.6, 2.6, "Financial-led")]:
        fig.add_annotation(x=x, y=y, text=t, showarrow=False, font=dict(color="#94A3B8", size=11))
    fig.update_xaxes(range=[2, 10.3], title="Financial relevance to VCL  →")
    fig.update_yaxes(range=[2.5, 10.3], title="Impact on people & environment  →")
    return _style(fig, 520)


# --- Evidence charts -------------------------------------------------------------------
def quality_bar(records: pd.DataFrame, indicator: str):
    d = records[records["indicator"] == indicator]
    g = d.groupby(["period", "value_type"], as_index=False)["value"].sum()
    fig = px.bar(g, x="period", y="value", color="value_type", barmode="stack",
                 color_discrete_map={"Actual": C_ACTUAL, "Estimate": C_EST})
    return _style(fig, 300, f"{indicator}: actual vs estimate")


def trace_heatmap(tbl: pd.DataFrame):
    p = tbl.pivot_table(index="Indicator", columns="Site", values="Actual share")
    v = tbl.pivot_table(index="Indicator", columns="Site", values="Verified share")
    z = ((p + v) / 2 * 100).round(0)
    fig = go.Figure(go.Heatmap(z=z.values, x=z.columns, y=z.index, zmin=0, zmax=100, text=z.values,
                               texttemplate="%{text:.0f}", colorscale=[[0, C_BAD], [0.6, C_EST], [1, C_ACTUAL]],
                               colorbar=dict(title="Trace<br>score")))
    return _style(fig, 380, "Traceability score (avg of actual share and verified share)")


def trend_line(records: pd.DataFrame, indicator: str):
    d = records[records["indicator"] == indicator].groupby(["period", "site"], as_index=False)["value"].sum()
    fig = px.line(d, x="period", y="value", color="site", markers=True, color_discrete_sequence=SEQ)
    return _style(fig, 300, f"{indicator} by site")


# --- Simulation charts -------------------------------------------------------------------
def gauge(value, title, maxv, suffix=""):
    fig = go.Figure(go.Indicator(mode="gauge+number", value=value, number=dict(suffix=suffix, font=dict(color=TXT)),
                                 title=dict(text=title, font=dict(color=TXT, size=14)),
                                 gauge=dict(axis=dict(range=[0, maxv]), bar=dict(color="#38BDF8"),
                                            bgcolor="rgba(255,255,255,0.05)",
                                            steps=[dict(range=[0, maxv * .4], color="rgba(45,212,191,.25)"),
                                                   dict(range=[maxv * .4, maxv * .7], color="rgba(245,158,11,.25)"),
                                                   dict(range=[maxv * .7, maxv], color="rgba(244,63,94,.3)")])))
    return _style(fig, 230)


def waterfall(r: dict):
    items = [("Tanker water", r["water_cost"]), ("Diesel backup", r["diesel_cost"]),
             ("Expedited freight", r["expedite_cost"]), ("Lost revenue", r["revenue_at_risk"])]
    fig = go.Figure(go.Waterfall(x=[i[0] for i in items] + ["Total hit"], y=[i[1] for i in items] + [0],
                                 measure=["relative"] * 4 + ["total"],
                                 increasing=dict(marker=dict(color=C_EST)), totals=dict(marker=dict(color=C_BAD)),
                                 connector=dict(line=dict(color=GRID))))
    fig.update_yaxes(title="INR crore")
    return _style(fig, 330, "What the disruption costs (₹ crore)")


def mc_hist(samples, base):
    fig = px.histogram(x=samples, nbins=40, color_discrete_sequence=["#818CF8"])
    p50, p95 = float(pd.Series(samples).quantile(.5)), float(pd.Series(samples).quantile(.95))
    fig.add_vline(x=p50, line_color=C_ACTUAL, annotation_text=f"P50 ₹{p50:.1f}cr")
    fig.add_vline(x=p95, line_color=C_BAD, annotation_text=f"P95 ₹{p95:.1f}cr")
    fig.update_xaxes(title="Total hit, ₹ crore")
    fig.update_yaxes(title="Runs")
    return _style(fig, 330, "1,000 random futures around your settings")


def preset_compare(rows: pd.DataFrame):
    fig = px.bar(rows, x="Scenario", y="Total hit (₹ cr)", color="Total hit (₹ cr)",
                 color_continuous_scale=[C_ACTUAL, C_EST, C_BAD])
    fig.update_coloraxes(showscale=False)
    return _style(fig, 330, "Scenario comparison")


# --- Animated charts -------------------------------------------------------------------
def animated_season(s, step=3):
    """Day-by-day replay of a dry season: water gap, tanker cover and cumulative cost."""
    need = s.demand_m3_day * (1 - s.reuse_share)
    start = 30
    days = list(range(0, 121, step))
    gap, tank, cost, c = [], [], [], 0.0
    for d in days:
        on = start <= d < start + s.disruption_days
        short = need * s.supply_cut if on else 0
        t = min(short, s.tanker_capacity)
        gap.append(max(0, short - t)); tank.append(t)
        c += t * s.tanker_price * step / 1e7
        cost.append(c)
    ymax = max(need * s.supply_cut, 1) * 1.15
    cmax = max(cost[-1], 0.1) * 1.15

    def frame(i):
        return go.Frame(name=str(days[i]), data=[
            go.Scatter(x=days[:i+1], y=tank[:i+1], fill="tozeroy", line=dict(color="#38BDF8"), name="Tanker water"),
            go.Scatter(x=days[:i+1], y=gap[:i+1], fill="tozeroy", line=dict(color=C_BAD), name="Unmet demand"),
            go.Scatter(x=days[:i+1], y=cost[:i+1], line=dict(color=C_EST, width=3), name="Cumulative cost (₹ cr)",
                       xaxis="x2", yaxis="y2")])

    fig = go.Figure(data=[go.Scatter(x=[0], y=[0], name="Tanker water"), go.Scatter(x=[0], y=[0], name="Unmet demand"),
                          go.Scatter(x=[0], y=[0], name="Cumulative cost (₹ cr)", xaxis="x2", yaxis="y2")],
                    frames=[frame(i) for i in range(len(days))])
    fig.update_layout(
        xaxis=dict(domain=[0, .48], range=[0, 120], title="Day of season"),
        yaxis=dict(range=[0, ymax], title="m³ / day"),
        xaxis2=dict(domain=[.55, 1], range=[0, 120], title="Day of season", anchor="y2"),
        yaxis2=dict(range=[0, cmax], title="₹ crore", anchor="x2"),
        updatemenus=[dict(type="buttons", x=0, y=1.25, direction="left", buttons=[
            dict(label="▶ Play season", method="animate",
                 args=[None, dict(frame=dict(duration=90, redraw=True), fromcurrent=True, transition=dict(duration=0))]),
            dict(label="⏸ Pause", method="animate", args=[[None], dict(mode="immediate", frame=dict(duration=0))])])],
        sliders=[dict(x=0.05, len=0.9, currentvalue=dict(prefix="Day "),
                      steps=[dict(label=str(d), method="animate", args=[[str(d)], dict(mode="immediate",
                              frame=dict(duration=0, redraw=True), transition=dict(duration=0))]) for d in days])])
    _style(fig, 430, "Replay: how the dry season unfolds")
    fig.update_xaxes(gridcolor=GRID); fig.update_yaxes(gridcolor=GRID)
    return fig


def animated_traceability(tbl_by_period: pd.DataFrame):
    """Bubble per indicator-site moving through quarters: shows evidence quality improving or not."""
    fig = px.scatter(tbl_by_period, x="Actual share", y="Verified share", size="Records", color="Site",
                     animation_frame="Period", hover_name="Indicator", size_max=34, range_x=[-.05, 1.08],
                     range_y=[-.05, 1.08], color_discrete_sequence=SEQ)
    fig.add_shape(type="rect", x0=.8, x1=1.08, y0=.99, y1=1.08, line=dict(color=C_ACTUAL, dash="dot"))
    fig.update_xaxes(tickformat=".0%", title="Share of value that is Actual →")
    fig.update_yaxes(tickformat=".0%", title="Share of records verified →")
    fig.update_layout(updatemenus=[dict(type="buttons", x=0, y=1.2, buttons=[dict(
        label="▶ Play quarters", method="animate", args=[None, dict(frame=dict(duration=900, redraw=True),
                                                                      transition=dict(duration=500))])])])
    return _style(fig, 460, "Evidence quality by quarter (top-right = assurance-ready)")

"""Illustrative resilience stress-test for Pune. ALL parameters are ASSUMPTIONS, not case facts."""
from dataclasses import dataclass
import numpy as np


@dataclass
class Scenario:
    supply_cut: float = 0.30        # share of estate-network water lost on disruption days
    disruption_days: int = 45       # dry-season days with reduced supply
    tanker_price: float = 180.0     # INR per m3
    tanker_capacity: float = 700.0  # max m3/day tankers can add (traffic/permit limits)
    reuse_share: float = 0.0        # share of demand met by treated-water reuse
    grid_outage_hours: float = 60.0 # hours/yr of grid interruption
    diesel_cover: float = 0.6       # share of load generators can carry
    supplier_delay_days: int = 10   # single-source component delay
    daily_revenue_cr: float = 1.6   # INR crore per production day (assumption)
    demand_m3_day: float = 1200.0   # Pune daily water demand (assumption)


def run(s: Scenario) -> dict:
    need = s.demand_m3_day * (1 - s.reuse_share)
    short = need * s.supply_cut
    tanker = min(short, s.tanker_capacity)
    unmet = max(0.0, short - tanker)
    water_cost_cr = tanker * s.tanker_price * s.disruption_days / 1e7
    water_prod_loss = unmet / need if need else 0          # fraction output lost on those days
    water_days_lost = water_prod_loss * s.disruption_days

    uncovered = s.grid_outage_hours * (1 - s.diesel_cover) / 24
    power_days_lost = uncovered
    diesel_cost_cr = s.grid_outage_hours * 85 * 28 / 1e7   # 85 L/h x INR28/L (assumption)

    supplier_days_lost = s.supplier_delay_days * 0.5        # half of delay hits output after rescheduling
    expedite_cr = s.supplier_delay_days * 0.04

    days_lost = water_days_lost + power_days_lost + supplier_days_lost
    revenue_at_risk = days_lost * s.daily_revenue_cr
    extra_cost = water_cost_cr + diesel_cost_cr + expedite_cr
    return dict(tanker_m3_day=tanker, unmet_m3_day=unmet, water_cost=water_cost_cr,
                diesel_cost=diesel_cost_cr, expedite_cost=expedite_cr,
                water_days=water_days_lost, power_days=power_days_lost, supplier_days=supplier_days_lost,
                days_lost=days_lost, revenue_at_risk=revenue_at_risk, extra_cost=extra_cost,
                total_hit=revenue_at_risk + extra_cost)


def monte_carlo(s: Scenario, n: int = 1000, seed: int = 7) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        v = Scenario(**{**s.__dict__,
                        "supply_cut": float(np.clip(rng.normal(s.supply_cut, 0.08), 0, 0.9)),
                        "disruption_days": int(max(0, rng.normal(s.disruption_days, 12))),
                        "grid_outage_hours": float(max(0, rng.normal(s.grid_outage_hours, 20))),
                        "supplier_delay_days": int(max(0, rng.normal(s.supplier_delay_days, 5)))})
        out.append(run(v)["total_hit"])
    return np.array(out)


PRESETS = {
    "Baseline (last summer)": Scenario(),
    "Severe dry season": Scenario(supply_cut=0.5, disruption_days=75, grid_outage_hours=100),
    "Perfect storm": Scenario(supply_cut=0.55, disruption_days=80, grid_outage_hours=120, supplier_delay_days=25),
    "With mitigation (reuse + backup)": Scenario(supply_cut=0.5, disruption_days=75, grid_outage_hours=100,
                                                  reuse_share=0.3, diesel_cover=0.9, supplier_delay_days=5),
}

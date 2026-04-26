"""Inference wrapper: load sites, run MILP, return ranked + dual-values payload."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

from .models import SitingConstraints, cost_breakdown, solve_greedy, solve_milp

PROCESSED = Path(__file__).resolve().parents[2] / "data" / "processed"


@lru_cache(maxsize=1)
def _load_sites() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "sites.parquet")


def optimize(constraints: dict, n: int = 10) -> dict:
    df = _load_sites()
    c = SitingConstraints(
        n=int(n),
        renewable_pct_min=float(constraints.get("renewable_pct_min", 60.0)),
        latency_max_ms=float(constraints.get("latency_max_ms", 80.0)),
        water_min=float(constraints.get("water_min", 0.4)),
    )
    selected, duals = solve_milp(df, c)
    breakdown = cost_breakdown(selected)
    greedy = solve_greedy(df, c)
    greedy_breakdown = cost_breakdown(greedy)

    cols = [
        "site_id", "country", "region", "lat", "lon",
        "grid_mix_renewable_pct", "climate_cooling_factor",
        "water_availability", "latency_ms_to_users",
        "land_cost", "total_cost_usd",
    ]
    return {
        "ranked_sites": selected[cols].to_dict(orient="records"),
        "greedy_baseline": greedy[cols].to_dict(orient="records"),
        "cost_breakdown": breakdown,
        "greedy_cost_breakdown": greedy_breakdown,
        "dual_values": duals,
        "constraints": constraints,
    }

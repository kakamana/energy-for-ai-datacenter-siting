"""Feature engineering for the siting model (constraint-feasibility flags)."""
from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC_FEATURES = [
    "grid_mix_renewable_pct",
    "climate_cooling_factor",
    "water_availability",
    "latency_ms_to_users",
    "land_cost",
    "total_cost_usd",
]
CATEGORICAL_FEATURES = ["country"]


def add_engineered(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived flags that the LP/MILP and the UI use as constraint indicators."""
    out = df.copy()
    out["cost_per_renewable_pct"] = out["total_cost_usd"] / out["grid_mix_renewable_pct"].clip(lower=1.0)
    out["water_stress_flag"] = (out["water_availability"] < 0.4).astype(int)
    out["high_latency_flag"] = (out["latency_ms_to_users"] > 100).astype(int)
    return out


def build_feature_pipeline() -> Pipeline:
    numeric = Pipeline(steps=[("scaler", StandardScaler())])
    categorical = Pipeline(
        steps=[("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]
    )
    pre = ColumnTransformer(
        transformers=[
            ("num", numeric, NUMERIC_FEATURES),
            ("cat", categorical, CATEGORICAL_FEATURES),
        ]
    )
    return Pipeline(steps=[("pre", pre)])

"""Synthetic candidate-site generator for the data-center siting MILP."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROCESSED = DATA_DIR / "processed"

# Country-bucket prior with rough lat/lon centroid + climate + grid-renewable bias.
COUNTRY_PROFILES = [
    # (country, lat, lon, renewable_mean, climate_cooling_mean, water_mean, land_cost_mean, latency_user_mean)
    ("US-PNW",   46.0, -120.0, 80,  0.7, 0.85, 12_000,  60),
    ("US-CA",    37.0, -120.0, 50,  1.0, 0.45, 35_000,  45),
    ("US-MIDW",  41.0,  -90.0, 35,  0.9, 0.80, 10_000,  55),
    ("US-SE",    33.0,  -84.0, 25,  1.3, 0.70, 11_000,  60),
    ("US-TX",    31.0,  -98.0, 40,  1.4, 0.55, 14_000,  65),
    ("CA",       55.0,  -95.0, 75,  0.6, 0.85,  9_000,  80),
    ("BR",      -10.0,  -55.0, 80,  1.4, 0.75,  6_000, 130),
    ("GB",       54.0,   -2.0, 45,  0.7, 0.80, 30_000,  35),
    ("IE",       53.0,   -8.0, 50,  0.7, 0.80, 28_000,  40),
    ("FR",       46.0,    2.0, 75,  0.8, 0.70, 22_000,  35),
    ("DE",       51.0,   10.0, 55,  0.8, 0.65, 24_000,  40),
    ("NL",       52.0,    5.0, 35,  0.8, 0.65, 32_000,  35),
    ("SE",       62.0,   15.0, 95,  0.5, 0.85, 12_000,  55),
    ("NO",       62.0,   10.0, 98,  0.5, 0.90, 11_000,  55),
    ("FI",       64.0,   26.0, 85,  0.5, 0.85, 10_000,  60),
    ("ES",       40.0,   -4.0, 60,  1.2, 0.55, 18_000,  55),
    ("IT",       42.0,   12.0, 45,  1.2, 0.55, 26_000,  55),
    ("PL",       52.0,   19.0, 30,  0.9, 0.70, 14_000,  50),
    ("UAE",      24.0,   54.0, 18,  1.6, 0.20, 28_000,  90),
    ("SA",       24.0,   45.0, 12,  1.6, 0.20, 22_000,  95),
    ("ZA",      -29.0,   24.0, 10,  1.0, 0.45, 10_000, 130),
    ("EG",       27.0,   30.0, 12,  1.5, 0.20, 12_000, 100),
    ("IN",       21.0,   78.0, 22,  1.4, 0.40,  8_000, 110),
    ("CN",       35.0,  105.0, 30,  1.0, 0.45, 16_000, 110),
    ("JP",       36.0,  138.0, 22,  1.0, 0.65, 40_000,  70),
    ("KR",       37.0,  127.0, 12,  1.0, 0.60, 38_000,  75),
    ("SG",        1.3,  103.8, 18,  1.5, 0.55, 60_000,  80),
    ("AU-E",    -33.0,  150.0, 35,  1.1, 0.40, 18_000, 130),
    ("AU-S",    -34.0,  138.0, 60,  1.0, 0.30, 14_000, 135),
    ("NZ",      -41.0,  173.0, 85,  0.8, 0.85, 16_000, 145),
    ("ID",       -2.0,  118.0, 18,  1.5, 0.60,  9_000, 120),
    ("VN",       16.0,  108.0, 35,  1.4, 0.65,  7_000, 115),
    ("TR",       39.0,   35.0, 42,  1.0, 0.50, 16_000,  70),
    ("AR",      -34.0,  -64.0, 35,  1.0, 0.55,  9_000, 145),
]


def generate_sites(n: int = 10_000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    profiles = pd.DataFrame(
        COUNTRY_PROFILES,
        columns=[
            "country", "lat0", "lon0", "renew_mean", "clim_mean",
            "water_mean", "land_mean", "lat_user_mean",
        ],
    )
    weights = np.ones(len(profiles))
    pick = rng.choice(len(profiles), size=n, p=weights / weights.sum())
    rows = []
    for i, idx in enumerate(pick):
        p = profiles.iloc[idx]
        lat = float(p["lat0"]) + float(rng.normal(0, 1.6))
        lon = float(p["lon0"]) + float(rng.normal(0, 2.4))
        renew = float(np.clip(rng.normal(p["renew_mean"], 8), 1, 99))
        clim = float(np.clip(rng.normal(p["clim_mean"], 0.12), 0.4, 1.8))
        water = float(np.clip(rng.normal(p["water_mean"], 0.10), 0.05, 1.0))
        latency = float(np.clip(rng.normal(p["lat_user_mean"], 12), 10, 250))
        land_cost = float(max(1_000, rng.normal(p["land_mean"], p["land_mean"] * 0.25)))

        # Composite cost: land + cooling premium + water-stress premium + permit risk.
        power_cost = 1_000 * (1 + clim * 0.5)
        water_premium = (1 - water) * 4_000
        permit_risk = 2_000 if p["country"] in {"CN", "SA", "EG", "VN", "ID"} else 800
        total_cost = land_cost + power_cost + water_premium + permit_risk

        rows.append(
            dict(
                site_id=f"site-{i:06d}",
                country=p["country"],
                region=f"{p['country']}-r{idx:02d}",
                lat=round(lat, 4),
                lon=round(lon, 4),
                grid_mix_renewable_pct=round(renew, 1),
                climate_cooling_factor=round(clim, 3),
                water_availability=round(water, 3),
                latency_ms_to_users=round(latency, 1),
                land_cost=round(land_cost, 2),
                total_cost_usd=round(total_cost, 2),
            )
        )
    return pd.DataFrame(rows)


def write_processed() -> Path:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df = generate_sites()
    out = PROCESSED / "sites.parquet"
    df.to_parquet(out, index=False)
    return out


if __name__ == "__main__":
    out = write_processed()
    print(f"wrote -> {out}")

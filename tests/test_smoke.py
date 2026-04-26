from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_data_deterministic():
    from dc_siting.data import generate_sites

    a = generate_sites(n=200, seed=42)
    b = generate_sites(n=200, seed=42)
    assert (a == b).all().all()
    assert len(a) == 200
    assert {"site_id", "country", "total_cost_usd"}.issubset(a.columns)


def test_solve_greedy_runs():
    from dc_siting.data import generate_sites
    from dc_siting.models import SitingConstraints, solve_greedy

    df = generate_sites(n=500, seed=42)
    res = solve_greedy(df, SitingConstraints(n=5, renewable_pct_min=0,
                                             latency_max_ms=200, water_min=0.0))
    assert len(res) == 5

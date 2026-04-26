"""FastAPI for Energy-for-AI Data-Center Siting Optimizer."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="DC Siting Optimizer", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Constraints(BaseModel):
    renewable_pct_min: float = Field(60.0, ge=0, le=100)
    latency_max_ms: float = Field(80.0, gt=0)
    water_min: float = Field(0.4, ge=0, le=1)


class OptimizeRequest(BaseModel):
    constraints: Constraints
    n: int = Field(10, ge=1, le=50)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/optimize_siting")
def optimize_siting(req: OptimizeRequest):
    try:
        from dc_siting.serve import optimize
        return optimize(req.constraints.model_dump(), n=req.n)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=f"sites not built yet: {exc}")
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))

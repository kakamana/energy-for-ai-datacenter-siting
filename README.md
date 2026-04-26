# Energy-for-AI Data-Center Siting Optimizer

> **Where should the next AI data-center go?** A MILP optimizer over 10,000 candidate global sites, ranking by total cost subject to renewables, latency, water, and land-cost constraints.

![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![Made in Dubai](https://img.shields.io/badge/made%20in-Dubai-c4a000)

## Why this project
- Hyperscale build-out is constrained by grid headroom, water, and latency to users - not by land alone. This project models that as a MILP and lets a planner trade off constraints interactively.
- A small-scale solve fits comfortably in `PuLP` and runs in seconds; the pattern scales to commercial solvers.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology - MILP + greedy baseline](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) - [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) - [Source](./src/dc_siting/) - [API](./api/main.py) - [UI](./ui/app/page.tsx)

## Headline results (target)

| Metric | Greedy baseline | MILP optimum | Target |
|---|---|---|---|
| Mean cost over top-10 (USD-bn) | 5.8 | **4.3** | -25% |
| Renewable-mix at chosen sites (%) | 41 | **63** | +22 pts |
| Latency-feasible fraction | 72% | **100%** | +28 pts |
| p95 solve time (n=10) | n/a | **< 2 s** | tractable |

## Quickstart

```bash
pip install -e ".[dev]"
python -m dc_siting.data
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python - pandas - PuLP - scipy - sklearn - matplotlib - seaborn - FastAPI - Next.js - Tailwind

## Author
Asad - MADS @ University of Michigan - Dubai HR

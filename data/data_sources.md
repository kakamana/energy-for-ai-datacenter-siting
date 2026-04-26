# Data Sources - Data-Center Siting

## Primary (synthetic)
| # | Source | Where | Notes |
|---|--------|-------|-------|
| 1 | Synthetic candidate sites | `src/dc_siting/data.py::generate_sites` | 10,000 rows, seed=42 |

## Reference (cited, not loaded)
| Source | URL | Use |
|--------|-----|-----|
| IEA Data Centres | https://www.iea.org/energy-system/buildings/data-centres-and-data-transmission-networks | Demand context |
| WRI Aqueduct | https://www.wri.org/aqueduct | Water-stress scoring (real prod join) |
| RIPE Atlas | https://atlas.ripe.net/ | Real latency measurements |
| Open Power System Data | https://open-power-system-data.org/ | Grid-mix data |
| EU JRC siting reviews | https://joint-research-centre.ec.europa.eu/ | Permit/regulatory benchmarks |

## Reproducing
```bash
python -m dc_siting.data
# -> data/processed/sites.parquet
```

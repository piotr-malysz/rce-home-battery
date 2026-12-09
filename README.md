# rce-home-battery

Does a home LFP battery pay for a Polish prosumer in net-billing, who sells at the quarter-hour market price RCE,
once the battery's ageing is priced? And how should it be run and sized?

Status: **scaffold, no results yet.** The research design, hypotheses and data sources are fixed in
[PLAN.md](PLAN.md) before any data were downloaded.

## What is implemented

| module | content | tested |
|---|---|---|
| `tariffs.py` | net-billing deposit: RCE x 1.23, zero for negative RCE, 12-month FIFO expiry, refund cap; energy vs distribution charges; deposit shadow price | yes |
| `controllers.py` | C0 no battery, C1 greedy self-consumption, C* perfect-foresight LP (HiGHS) rolling by day; export cap of the 2.2x rule | yes |
| `ageing.py` | rainflow cycle counting of the SoC path, Miner damage on a depth-of-discharge life curve, square-root calendar fade | yes (logic); parameters are **illustrative, not calibrated** |
| `economics.py` | NPV with replacement at a state-of-health threshold | yes |
| `data.py` | PSE API v2 (`rce-pln`, `his-wlk-cal`), Open-Meteo archive; per-day cache with retrieval time | parsing only, no live calls in tests |

Next: forecast-driven controllers C2-C4, ageing parameters fitted to the Naumann et al. LFP data and checked against
Figgener et al., household profiles, 2026 distribution tariffs, the walk-forward backtest.

## Usage

```bash
pip install -e ".[dev]"
rcebat demo            # synthetic fortnight; tests the pipeline, not the hypotheses
pytest
ruff check .
```

## Data

PSE publishes no licence for its API data, so the repository does not contain them: they are downloaded at run time
into `data/` (ignored by git). Open-Meteo data are CC BY 4.0. See PLAN.md for every source.

## Licence

MIT

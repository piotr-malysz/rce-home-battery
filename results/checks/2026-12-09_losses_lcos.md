# Exploratory checks: system losses and levelised cost (2026-12-09, before any backtest)

Inputs as in the field check: 74 HTW Berlin households (2010), PVGIS PV for Warsaw (2010), PV kWp = 1.5 x annual MWh,
controller C1. Prices are round assumptions for orientation, not backtest inputs: import 1.00 PLN/kWh (G11 2026 is
0.96-1.10 PLN/kWh gross with distribution), export value 0.25 or 0.10 PLN/kWh.

## 1. Part-load inverter losses and standby (`analysis/losses_check.py`)

Discharge-path loss P_loss = p0 + k1 P + k2 P^2 (Schmidt-Sauer / Jantsch form, as in HTW PerMod), k1 = 0.0109,
k2 = 6.95e-7 1/W, fitted to one 10 kW hybrid in the HTW Stromspeicher-Inspektion 2026 (97.8 % at 10 kW, 90 % at
500 W, 66 % at 100 W). p0 and standby (drawn from the grid when the battery is idle) span the tested devices.
Battery 5 kWh-class half-cycle efficiency 0.98 on discharge, charge path 0.95. Baseline: constant 0.95 / 0.95.

| device archetype | p0, W | standby, W | battery saving vs baseline, median (worst household) |
|---|---|---|---|
| best tested (86 % at 100 W) | 15 | 4 | -2 % (-11 %) |
| median (76 % at 100 W) | 30 | 15 | -9 % (-32 %) |
| worst named (66 % at 100 W) | 50 | 64 | -32 % (-106 %) |

(export value 0.25 PLN/kWh; with 0.10: -2 %, -7 %, -25 %). At 15-minute resolution these are lower bounds: HTW
found most night-time discharge below 300 W at 1-second resolution, where the fixed loss dominates.

## 2. Levelised cost of storage (`analysis/lcos_check.py`)

Delivered energy under C1, median household: 218 kWh per kWh of capacity a year when sized 1 kWh per kWp (6.9 kWh),
170 when sized at the PME2 floor of 10 kWh. LCOS = (capex - subsidy) / sum of discounted delivered energy, 5 %, PME2
subsidy = min(30 %, 800 PLN/kWh); capital only.

| sizing | capex, PLN/kWh installed | 10 y, 1.0 pp/yr | 10 y, 2.5 pp/yr | 15 y, 1.0 pp/yr | 15 y, 2.5 pp/yr |
|---|---|---|---|---|---|
| 1 kWh/kWp, subsidised | 2000 | 0.87 | 0.94 | 0.66 | 0.74 |
| 10 kWh, subsidised | 2000 | 1.12 | 1.20 | 0.85 | 0.95 |
| 10 kWh, subsidised | 2500 | 1.39 | 1.50 | 1.06 | 1.19 |
| 10 kWh, no subsidy | 2000 | 1.59 | 1.72 | 1.21 | 1.35 |

Break-even needs LCOS + (export value forgone / round-trip efficiency) below the avoided import price, i.e. LCOS
below roughly 0.75-0.95 PLN/kWh. Reading: under C1 the fade rate moves LCOS by under 12 %, while capex, service life
and the 10 kWh floor move it by 30-70 %. The ageing model matters for dispatch (wear cost) far more than for the
plain self-consumption investment.

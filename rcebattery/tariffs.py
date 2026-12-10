"""Polish net-billing settlement for a prosumer paid at RCE.

Rules as of 2026-12 (see PLAN.md, "Rules modelled"):
- exported energy is valued at RCE x 1.23 and credited to the prosumer deposit;
- a negative RCE credits nothing;
- each monthly credit can pay for purchased energy for 12 months, oldest first;
- what is left of a credit after 12 months is refunded up to a cap (30% under RCE, 20% under RCEm) and the rest
  is forfeited;
- the deposit pays for energy only, never for distribution or fixed charges.

Two points are assumptions, flagged in PLAN.md as open questions:
- a credit can already pay for energy bought in the month it was earned;
- the refund cap is a share of the export value without the 1.23 factor (``refund_base_includes_factor=False``).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class NetBillingRules:
    correction_factor: float = 1.23
    deposit_months: int = 12
    refund_cap_share: float = 0.30
    refund_base_includes_factor: bool = False


@dataclass(frozen=True)
class ImportTariff:
    """Cost of energy bought from the grid, PLN per kWh, VAT included.

    ``energy_price`` is the seller's price, either a constant or a series aligned with the simulation index
    (dynamic tariff). Only this part can be paid from the deposit. ``distribution_variable`` covers every per-kWh
    charge that the deposit cannot pay (network, quality, RES, cogeneration fees). ``fixed_monthly`` covers
    subscription and fixed network charges.
    """

    energy_price: float | pd.Series
    distribution_variable: float | pd.Series
    fixed_monthly: float = 0.0

    def energy_price_series(self, index: pd.Index) -> pd.Series:
        if isinstance(self.energy_price, pd.Series):
            return self.energy_price.reindex(index)
        return pd.Series(float(self.energy_price), index=index)

    def distribution_series(self, index: pd.Index) -> pd.Series:
        if isinstance(self.distribution_variable, pd.Series):
            return self.distribution_variable.reindex(index)
        return pd.Series(float(self.distribution_variable), index=index)

    @property
    def varies(self) -> bool:
        return isinstance(self.energy_price, pd.Series) or isinstance(self.distribution_variable, pd.Series)

    def marginal_price(self, index: pd.Index) -> pd.Series:
        """Full cost of one more kWh imported (energy plus variable distribution)."""
        return self.energy_price_series(index) + self.distribution_series(index)


# --- 2026 tariffs (PLAN.md, "Import tariffs G12 and dynamic, design"); gross PLN/kWh ---------------------------------

VAT = 1.23
G11_ENERGY, G11_DISTRIBUTION = 0.62, 0.40
G12_ENERGY = (0.7027, 0.4665)  # day, night: mean of the 2026 URE tariffs of PGE Obrot, Tauron, Enea, Energa Obrot
G12_DISTRIBUTION = (0.4476, 0.1425)  # day, night: mean network rate of five operators + quality, RES, cogeneration
G12_CHEAP_HOURS = frozenset({22, 23, 0, 1, 2, 3, 4, 5, 13, 14})  # local clock hours of the night zone
DYNAMIC_ADDER = 0.005 + 0.082  # excise + seller component, net PLN/kWh (Enea "Ceny Dynamiczne MAX", 2026)


def g12_cheap(index: pd.DatetimeIndex, tz: str = "Europe/Warsaw") -> np.ndarray:
    return np.isin(index.tz_convert(tz).hour, list(G12_CHEAP_HOURS))


def tariff_g11() -> ImportTariff:
    return ImportTariff(energy_price=G11_ENERGY, distribution_variable=G11_DISTRIBUTION)


def tariff_g12(index: pd.DatetimeIndex) -> ImportTariff:
    cheap = g12_cheap(index)
    return ImportTariff(energy_price=pd.Series(np.where(cheap, G12_ENERGY[1], G12_ENERGY[0]), index=index),
                        distribution_variable=pd.Series(np.where(cheap, G12_DISTRIBUTION[1], G12_DISTRIBUTION[0]),
                                                        index=index))


def day_ahead_hourly(rce: pd.Series) -> pd.Series:
    """Hourly day-ahead price on the quarter-hour index: the mean of each clock hour's quarter-hour RCE."""
    hour = rce.index.tz_convert("UTC").floor("h")
    return rce.groupby(hour).transform("mean")


def tariff_dynamic(rce: pd.Series) -> ImportTariff:
    """Energy at (day-ahead price + excise + seller component) x VAT, negative prices passed through; G12
    distribution."""
    g12 = tariff_g12(rce.index)
    return ImportTariff(energy_price=VAT * (day_ahead_hourly(rce) + DYNAMIC_ADDER),
                        distribution_variable=g12.distribution_variable)


def export_value(rce_pln_per_kwh: pd.Series, export_kwh: pd.Series, factor: float = 1.0) -> pd.Series:
    """Value of exported energy: negative RCE earns zero."""
    return np.maximum(rce_pln_per_kwh, 0.0) * export_kwh * factor


def settle(
    flows: pd.DataFrame,
    rce: pd.Series,
    tariff: ImportTariff,
    rules: NetBillingRules = NetBillingRules(),
) -> pd.DataFrame:
    """Monthly bill of a net-billing prosumer.

    ``flows`` needs columns ``import_kwh`` (all energy taken from the grid) and ``export_kwh`` on a DatetimeIndex.
    Returns one row per month with the deposit ledger and the cash paid.
    """
    idx = flows.index
    local = idx.tz_localize(None) if idx.tz is not None else idx
    month = local.to_period("M")
    energy_cost = (tariff.energy_price_series(idx) * flows["import_kwh"]).groupby(month).sum()
    dist_cost = (tariff.distribution_series(idx) * flows["import_kwh"]).groupby(month).sum()
    base_value = export_value(rce.reindex(idx), flows["export_kwh"]).groupby(month).sum()
    credit = base_value * rules.correction_factor
    refund_base = credit if rules.refund_base_includes_factor else base_value

    months = energy_cost.index
    lots: list[list] = []  # [month, remaining amount, refund cap]
    fate: dict = {}  # month of the lot -> credit, refund, forfeited, open
    rows = []
    for m in months:
        refund = forfeited = 0.0
        # expire lots older than the deposit window, before this month's purchases
        keep = []
        for lot in lots:
            if (m - lot[0]).n >= rules.deposit_months:
                paid_back = min(lot[1], lot[2])
                refund += paid_back
                forfeited += lot[1] - paid_back
                fate[lot[0]].update(refund=paid_back, forfeited=lot[1] - paid_back, open=False)
            else:
                keep.append(lot)
        lots = keep
        lots.append([m, float(credit.get(m, 0.0)), rules.refund_cap_share * float(refund_base.get(m, 0.0))])
        fate[m] = {"credit": float(credit.get(m, 0.0)), "refund": 0.0, "forfeited": 0.0, "open": True}

        due = float(energy_cost[m])
        used = 0.0
        for lot in lots:  # oldest first
            take = min(lot[1], due - used)
            lot[1] -= take
            used += take
            if used >= due:
                break
        rows.append(
            {
                "month": m,
                "energy_cost": due,
                "deposit_credit": float(credit.get(m, 0.0)),
                "deposit_used": used,
                "energy_paid_cash": due - used,
                "distribution_cost": float(dist_cost[m]),
                "fixed_cost": tariff.fixed_monthly,
                "refund": refund,
                "forfeited": forfeited,
                "deposit_balance": sum(lot[1] for lot in lots),
            }
        )
    out = pd.DataFrame(rows).set_index("month")
    out["cash_paid"] = out["energy_paid_cash"] + out["distribution_cost"] + out["fixed_cost"] - out["refund"]
    out.attrs["lots"] = pd.DataFrame.from_dict(fate, orient="index")
    return out


def marginal_deposit_value(bill: pd.DataFrame, rules: NetBillingRules = NetBillingRules()) -> pd.Series:
    """Value of one more PLN of deposit credited in each month, from the fate of that month's lot.

    A lot that was used up for energy, or whose unused rest fitted under its refund cap, turns an extra PLN into a
    PLN (used or refunded). A lot whose rest exceeded the cap loses the extra credit, but the extra export also raises
    the cap: per PLN of credit that is ``refund_cap_share / correction_factor`` (0.24 with the default rules), or
    ``refund_cap_share`` when the refund base includes the factor. Lots still open at the end of the bill are NaN.
    """
    lots = bill.attrs["lots"]
    capped = rules.refund_cap_share * (1.0 if rules.refund_base_includes_factor else 1.0 / rules.correction_factor)
    value = pd.Series(np.where(lots["forfeited"] > 1e-9, capped, 1.0), index=lots.index, dtype=float)
    value[lots["open"].astype(bool)] = np.nan
    return value


def deposit_shadow_price(bill: pd.DataFrame, rules: NetBillingRules = NetBillingRules()) -> float:
    """Share of the credited deposit that turned into money: used for energy, refunded, or (for the balance still
    open at the end of the sample) assumed worth the refund cap share. Used as the marginal value of one PLN of
    deposit inside the optimiser; approximate, because the refund cap applies per month of export."""
    credited = float(bill["deposit_credit"].sum())
    if credited <= 0:
        return 1.0
    open_balance = float(bill["deposit_balance"].iloc[-1])
    realised = float(bill["deposit_used"].sum() + bill["refund"].sum()) + rules.refund_cap_share * open_balance
    return float(min(max(realised / credited, 0.0), 1.0))

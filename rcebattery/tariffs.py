"""Polish net-billing settlement for a prosumer paid at RCE.

Rules as of 2026-12 (see PLAN.md, "Rules modelled" and "Second corrections, design"):
- import and export are balanced over each clock hour; the hour's net export is split equally over its quarter-hours
  and each part valued at that quarter's RCE (``netting="hour"``);
- exported energy is valued at RCE x 1.23 and credited to the prosumer deposit; a negative RCE credits nothing;
- a month's credit is assigned in the next month and pays for purchased energy for 12 months from then, oldest first
  (``deposit_next_month=True``);
- what is left of a credit after that is refunded up to a cap (30% under RCE, 20% under RCEm) of the export value
  without the 1.23 factor, and the rest is forfeited;
- the deposit pays for energy only, never for distribution or fixed charges.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class NetBillingRules:
    """``netting``: "hour" balances import and export over each clock hour (the sellers' rule); "step" per quarter-hour
    (round 1). ``deposit_next_month``: a month's credit is usable from the next month for ``deposit_months`` months
    (the rule); False makes it usable from the export month itself (round 1). ``capacity_fee``: the yearly bill
    includes the household capacity charge by import tier (``capacity_fee_yearly``; second corrections, design 9),
    added by ``evaluate.steady_state``, not by ``settle``; False leaves it out (round 1; until 2026-12-13 the module
    switch ``evaluate.CAPACITY_FEE_TIERS``)."""

    correction_factor: float = 1.23
    deposit_months: int = 12
    refund_cap_share: float = 0.30
    refund_base_includes_factor: bool = False
    netting: str = "hour"
    deposit_next_month: bool = True
    capacity_fee: bool = True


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


# --- G12 per operator (PLAN.md, "G12 per operator, design"); gross PLN/kWh ------------------------------------------

_NETWORK_EXTRA = 0.0408 + 0.0090 + 0.0037  # quality, RES and cogeneration rates, gross


def _energy(net_ex_excise: float) -> float:
    return round((net_ex_excise + 0.005) * VAT, 4)


OPERATORS = {
    # operator: (G11 energy, G11 network, (G12 energy day, night), (G12 network day, night), layout)
    "PGE": (_energy(0.498), 0.43, (_energy(0.5656), _energy(0.3718)), (0.4937, 0.0941), "pge"),
    "Tauron": (_energy(0.497), 0.3031, (_energy(0.5430), _energy(0.4130)), (0.3494, 0.0686), "standard"),
    "Enea": (_energy(0.498), 0.3021, (_energy(0.5779), _energy(0.3369)), (0.3418, 0.1123), "standard"),
    "Energa": (_energy(0.497), 0.4287, (_energy(0.5789), _energy(0.3753)), (0.4728, 0.1017), "standard"),
    "Stoen": (round(0.5050 * VAT, 4), 0.2881, (round(0.5394 * VAT, 4), round(0.4295 * VAT, 4)), (0.3130, 0.0683),
              "standard"),  # seller E.ON Polska, whose prices include excise
}
G12_LAYOUTS = {
    "standard": {m: frozenset({22, 23, 0, 1, 2, 3, 4, 5, 13, 14}) for m in range(1, 13)},
    "pge": {m: frozenset({22, 23, 0, 1, 2, 3, 4, 5} | ({15, 16} if 4 <= m <= 9 else {13, 14}))
            for m in range(1, 13)},
}


def g12_cheap_layout(index: pd.DatetimeIndex, layout: str = "standard", clock: str = "local",
                     tz: str = "Europe/Warsaw") -> np.ndarray:
    """Night-zone steps of a G12 layout. ``clock="winter"``: the meter keeps winter time (UTC+1) all year, as the
    operator tariffs set unless the meter switches itself, so in summer the zones fall one hour later on the local
    clock; the month is taken on the same clock."""
    t = index.tz_convert("Etc/GMT-1") if clock == "winter" else index.tz_convert(tz)
    hours, months = t.hour.to_numpy(), t.month.to_numpy()
    table = G12_LAYOUTS[layout]
    out = np.zeros(len(index), dtype=bool)
    for m in range(1, 13):
        sel = months == m
        out[sel] = np.isin(hours[sel], list(table[m]))
    return out


def tariff_g11_operator(operator: str) -> ImportTariff:
    e, d = OPERATORS[operator][:2]
    return ImportTariff(energy_price=e, distribution_variable=d + _NETWORK_EXTRA)


def tariff_g12_operator(index: pd.DatetimeIndex, operator: str | None, layout: str | None = None,
                        clock: str = "local") -> ImportTariff:
    """G12 of ``operator`` (rates and layout), or with ``operator=None`` the mean rates of ``tariff_g12``; ``layout``
    overrides the operator's layout."""
    if operator is None:
        energy, network = G12_ENERGY, (G12_DISTRIBUTION[0] - _NETWORK_EXTRA, G12_DISTRIBUTION[1] - _NETWORK_EXTRA)
        layout = layout or "standard"
    else:
        _, _, energy, network, own = OPERATORS[operator]
        layout = layout or own
    cheap = g12_cheap_layout(index, layout, clock)
    return ImportTariff(energy_price=pd.Series(np.where(cheap, energy[1], energy[0]), index=index),
                        distribution_variable=pd.Series(np.where(cheap, network[1], network[0]) + _NETWORK_EXTRA,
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


# Capacity charge for households ("opłata mocowa"), 2026 and unchanged for 2027 (URE): a flat monthly rate whose tier
# is set by the year's energy taken from the grid. (upper bound of the tier in kWh/yr, net PLN per month)
CAPACITY_FEE_TIERS = ((500.0, 4.29), (1200.0, 10.31), (2800.0, 17.18), (float("inf"), 24.05))


def capacity_fee_yearly(import_kwh_per_year: float, vat: float = 1.23) -> float:
    """Gross capacity charge for a year, PLN: below 500 kWh, 500 to 1,200, above 1,200 to 2,800, above 2,800."""
    x = float(import_kwh_per_year)
    if x < CAPACITY_FEE_TIERS[0][0]:
        rate = CAPACITY_FEE_TIERS[0][1]
    else:
        rate = next(r for top, r in CAPACITY_FEE_TIERS[1:] if x <= top)
    return 12.0 * rate * vat


def export_value(rce_pln_per_kwh: pd.Series, export_kwh: pd.Series, factor: float = 1.0) -> pd.Series:
    """Value of exported energy: negative RCE earns zero."""
    return np.maximum(rce_pln_per_kwh, 0.0) * export_kwh * factor


def _hour_key(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """The clock hour of each step (in UTC, which keeps DST days unambiguous; offsets are whole hours)."""
    return (index.tz_convert("UTC") if index.tz is not None else index).floor("h")


def balance_hourly(flows: pd.DataFrame) -> pd.DataFrame:
    """Hourly balancing at the meter: import and export are summed over each clock hour and netted; the net amount is
    split equally over the hour's steps (the hour's quantity divided by four and priced per quarter-hour). Same
    index and columns (``import_kwh``, ``export_kwh``)."""
    key = _hour_key(flows.index)
    net = (flows["import_kwh"] - flows["export_kwh"]).groupby(key).transform("sum")
    n = flows["import_kwh"].groupby(key).transform("size")
    return pd.DataFrame({"import_kwh": net.clip(lower=0.0) / n, "export_kwh": (-net).clip(lower=0.0) / n},
                        index=flows.index)


def hourly_export_price(rce: pd.Series) -> pd.Series:
    """Value of one more kWh exported in any quarter of a net-export hour under hourly balancing: the mean of the
    hour's max(RCE, 0), on the quarter-hour index (PLN/kWh, before the 1.23 factor)."""
    return np.maximum(rce, 0.0).groupby(_hour_key(rce.index)).transform("mean")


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
    if rules.netting == "hour":
        flows = balance_hourly(flows)
    elif rules.netting != "step":
        raise ValueError(f"unknown netting {rules.netting!r}")
    idx = flows.index
    local = idx.tz_localize(None) if idx.tz is not None else idx
    month = local.to_period("M")
    steps = {"energy cost": tariff.energy_price_series(idx) * flows["import_kwh"],
             "distribution cost": tariff.distribution_series(idx) * flows["import_kwh"],
             "export value": export_value(rce.reindex(idx), flows["export_kwh"])}
    for name, series in steps.items():  # second review, point 10: a gap in prices or flows must not pass as zero
        if series.isna().any():
            raise ValueError(f"settle: {name} is NaN at {int(series.isna().sum())} steps, first {series.index[series.isna()][0]}")
    energy_cost, dist_cost, base_value = (steps[k].groupby(month).sum() for k in steps)
    credit = base_value * rules.correction_factor
    refund_base = credit if rules.refund_base_includes_factor else base_value
    lag = 1 if rules.deposit_next_month else 0

    months = energy_cost.index
    lots: list[list] = []  # [month, remaining amount, refund cap]
    fate: dict = {}  # month of the lot -> credit, refund, forfeited, open
    rows = []
    for m in months:
        refund = forfeited = 0.0
        # expire lots older than the deposit window, before this month's purchases
        keep = []
        for lot in lots:
            if (m - lot[0]).n >= rules.deposit_months + lag:
                paid_back = min(lot[1], lot[2])
                refund += paid_back
                forfeited += lot[1] - paid_back
                fate[lot[0]].update(refund=paid_back, forfeited=lot[1] - paid_back, open=False)
            else:
                keep.append(lot)
        lots = keep
        new_lot = [m, float(credit.get(m, 0.0)), rules.refund_cap_share * float(refund_base.get(m, 0.0))]
        fate[m] = {"credit": float(credit.get(m, 0.0)), "refund": 0.0, "forfeited": 0.0, "open": True}
        if not lag:  # round 1: the month's own credit pays for the month's energy
            lots.append(new_lot)

        due = float(energy_cost[m])
        used = 0.0
        for lot in lots if due > 0 else ():  # oldest first; a negative cost (dynamic tariff) is credited in cash
            take = min(lot[1], due - used)
            lot[1] -= take
            used += take
            if used >= due:
                break
        if lag:  # assigned to the account in the next month
            lots.append(new_lot)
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
    open at the end of the sample) assumed worth what the refund cap pays per PLN of deposit: the cap share of the
    export value without the correction factor, 0.30 / 1.23 = 0.24, or 0.30 when the refund base includes the factor
    (review of 2026-12-11, Q33; second review, point 17). Used as
    the marginal value of one PLN of deposit inside the optimiser (``demo`` only); approximate, because the refund
    cap applies per month of export."""
    credited = float(bill["deposit_credit"].sum())
    if credited <= 0:
        return 1.0
    open_balance = float(bill["deposit_balance"].iloc[-1])
    capped = rules.refund_cap_share * (1.0 if rules.refund_base_includes_factor else 1.0 / rules.correction_factor)
    realised = float(bill["deposit_used"].sum() + bill["refund"].sum()) + capped * open_balance
    return float(min(max(realised / credited, 0.0), 1.0))

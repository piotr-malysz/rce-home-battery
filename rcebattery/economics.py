"""Investment arithmetic: NPV of yearly savings with battery replacement at a state-of-health threshold."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Investment:
    capex_pln: float
    subsidy_pln: float = 0.0
    discount_rate: float = 0.05
    years: int = 10
    replacement_soh: float = 0.80
    replacement_cost_share: float = 0.7  # replacement capex as a share of the initial capex


def npv(yearly_saving_pln: float, yearly_fade: float, inv: Investment) -> dict:
    """NPV of a battery whose saving scales with its remaining capacity.

    ``yearly_fade`` is the capacity lost per year as a fraction of nominal capacity (from ``ageing``). When the
    state of health falls below ``replacement_soh`` the battery is replaced at ``replacement_cost_share`` of the
    initial capex and restarts at full capacity.
    """
    value = -(inv.capex_pln - inv.subsidy_pln)
    soh = 1.0
    replacements = 0
    for year in range(1, inv.years + 1):
        value += yearly_saving_pln * soh / (1 + inv.discount_rate) ** year
        soh -= yearly_fade
        if soh < inv.replacement_soh and year < inv.years:
            value -= inv.replacement_cost_share * inv.capex_pln / (1 + inv.discount_rate) ** year
            soh = 1.0
            replacements += 1
    return {"npv_pln": value, "replacements": replacements, "final_soh": soh}

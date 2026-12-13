"""Headline numbers before and after a round of corrections. Run from the repo root with PYTHONPATH=. after the
reruns; reads the earlier results from git (commit BEFORE) and the new ones from results/.

- ``python3 analysis/before_after.py``: corrections of 2026-12-11 against 5d49f91, results/review/before_after.md;
- ``python3 analysis/before_after.py round2``: second corrections of 2026-12-12 against round 1 (5862884),
  results/review/before_after_round2.md."""

import io
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROUNDS = {
    "round1": ("5d49f91", Path("results/review/before_after.md"), "the corrections of 2026-12-11",
               "results as published until 2026-12-11", "\"Corrections after the review, design\""),
    "round2": ("5862884", Path("results/review/before_after_round2.md"), "the second corrections of 2026-12-12",
               "round-1 results of 2026-12-12, 05:45", "\"Second corrections, design\""),
}
ROUND = sys.argv[1] if len(sys.argv) > 1 else "round1"
BEFORE, OUT, TITLE, BEFORE_TEXT, DESIGN = ROUNDS[ROUND]
HEAD = ("naumann_lfp", "lab")


def read(path: str, old: bool) -> str:
    if old:
        return subprocess.run(["git", "show", f"{BEFORE}:{path}"], capture_output=True, text=True, check=True).stdout
    return Path(path).read_text()


def csv(path: str, old: bool) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(read(path, old)))


def net_table(old: bool) -> pd.DataFrame:
    """Net value after headline ageing, median device, per household, sizing and controller, from every controller
    run (stage 1 for C1 and C*, the later runs for the causal controllers)."""
    parts = []
    for folder, ctrls in (("backtest_stage1", ("C1", "Cstar_head")), ("backtest_stage2", ("C2", "C3")),
                          ("c3b_test", ("C3b",)), ("c4_test", ("C4",)), ("c5_test", ("C5", "C1d"))):
        a = csv(f"results/{folder}/ageing.csv", old)
        a = a[(a["model"] == HEAD[0]) & (a["scenario"] == HEAD[1]) & (a["device"] == "median")
              & a["controller"].isin(ctrls)]
        parts.append(a[["household", "pv_sizing", "controller", "net_value_pln", "saving_pln"]])
    return pd.concat(parts).drop_duplicates(["household", "pv_sizing", "controller"])


def forfeited(old: bool) -> pd.DataFrame:
    r = csv("results/backtest_stage1/runs.csv", old)
    r = r[(r["device"].isin(["median", "-"])) & r["controller"].isin(["C1", "Cstar_head"])]
    return r.pivot_table(index="pv_sizing", columns="controller", values="forfeited_pln", aggfunc="median")


def controller_rows() -> pd.DataFrame:
    rows = []
    for tag, old in (("before", True), ("after", False)):
        t = net_table(old)
        piv = t.pivot_table(index=["household", "pv_sizing"], columns="controller", values="net_value_pln")
        sample = piv.dropna(subset=["C3b"]).index  # the 25-household test sample
        for z in (1.0, 1.5):
            p_all = piv.xs(z, level="pv_sizing")
            p = piv.loc[[i for i in sample if i[1] == z]].xs(z, level="pv_sizing")
            row = {"": tag, "PV": f"{z:g}",
                   "C1 net (74)": p_all["C1"].median(),
                   "C* - C1 (74)": (p_all["Cstar_head"] - p_all["C1"]).median(),
                   "C2 - C1 (74)": (p_all["C2"] - p_all["C1"]).median(),
                   "C3 - C1": (p["C3"] - p["C1"]).median(),
                   "C3b - C1": (p["C3b"] - p["C1"]).median(),
                   "C3b share of C* gain": ((p["C3b"] - p["C1"]) / (p["Cstar_head"] - p["C1"])).median(),
                   "C4 - C3b": (p["C4"] - p["C3b"]).median(),
                   "C5 - C3b": (p["C5"] - p["C3b"]).median(),
                   "C1d - C1": (p["C1d"] - p["C1"]).median()}
            ff = forfeited(old)
            row["C* forfeits"] = ff.loc[z, "Cstar_head"]
            rows.append(row)
    out = pd.DataFrame(rows)
    for c in out.columns[2:]:
        out[c] = out[c].map(lambda v: f"{v:.0%}" if abs(v) < 2 and "share" in c else f"{v:+,.0f}" if "-" in c
                            else f"{v:,.0f}")
    return out.sort_values(["PV", ""], ascending=[True, False])


def table_after(text: str, heading: str) -> str:
    """The first markdown table after a line containing ``heading``."""
    i = text.find(heading)
    if i < 0:
        return f"(no section '{heading}')\n"
    lines = text[i:].splitlines()[1:]
    start = next(k for k, ln in enumerate(lines) if ln.startswith("|"))
    end = next((k for k in range(start, len(lines)) if not lines[k].startswith("|")), len(lines))
    return "\n".join(lines[start:end]) + "\n"


def pair(path: str, heading: str) -> str:
    return (f"Before:\n\n{table_after(read(path, True), heading)}\nAfter:\n\n{table_after(read(path, False), heading)}")


def h5_line(path: str, old: bool) -> str:
    m = re.search(r"\*\*H5 re-read\*\*.*", read(path, old))
    return m.group(0) if m else "-"


def main() -> None:
    ctrl = controller_rows()
    md = [f"# Before and after {TITLE}", "",
          f"Before: commit {BEFORE} ({BEFORE_TEXT}). After: the reruns with the corrections in PLAN.md, {DESIGN}. "
          "Medians over households, PLN per year, headline ageing (naumann_lfp lab), median device, 10 kWh, G11.", "",
          "## Controllers", "", "| " + " | ".join(ctrl.columns) + " |", "|" + "---|" * len(ctrl.columns)]
    md += ["| " + " | ".join(str(v) for v in r) + " |" for r in ctrl.itertuples(index=False)]
    md += ["", "C\\* - C1 and C2 - C1 over all 74 households; the rest over the 25-household test sample.", ""]
    for title, path, heading in (
            ("H3: break-even battery price", "results/h3/summary.md", "Break-even"),
            ("Tariffs: best option", "results/tariffs/summary.md", "Break-even price of 10 kWh"),
            ("Operators", "results/operators/summary.md", "## PV 1 kWp per MWh"),
            ("Costs: break-even battery price", "results/costs/summary.md", "## Break-even battery price"),
            ("Costs: 10 kWh options", "results/costs/summary.md", "## 10 kWh on the test sample")):
        md += [f"## {title}", "", pair(path, heading), ""]
    md += ["## H5", "", "Before: " + h5_line("results/costs/summary.md", True), "",
           "After: " + h5_line("results/costs/summary.md", False), ""]
    OUT.write_text("\n".join(md))
    print("\n".join(md[:30]))


if __name__ == "__main__":
    main()

"""Cote d'Ivoire dependency: correlation vs. causation design.

Panel for CIV (CFA franc, WAEMU) vs. comparators:
  GHA Ghana    - cocoa economy, floating currency, not CFA
  SEN Senegal  - CFA/WAEMU, different French exposure
  CMR Cameroon - CFA (CEMAC), oil economy
  NGA Nigeria  - large, floating/managed, oil economy

Outputs descriptive trends plus two illustrative
difference-in-differences comparisons (CIV vs GHA):
  * 1994 CFA devaluation (50%)
  * 2019-21 WAEMU reform (operations account closed, peg kept)

These are NOT proof of causation. See README for threats:
civil conflict 2002-2011, cocoa prices, commodity cycles,
COVID, and non-parallel pre-trends.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests

COUNTRIES = {"CIV": "Côte d'Ivoire", "GHA": "Ghana", "SEN": "Senegal",
             "CMR": "Cameroon", "NGA": "Nigeria"}
START, END = 1990, 2025
INDICATORS = {
    "NY.GDP.PCAP.KD.ZG": "gdp_per_capita_growth",
    "BX.KLT.DINV.WD.GD.ZS": "fdi_inflows_pct_gdp",
    "DT.ODA.ODAT.GN.ZS": "oda_received_pct_gni",
    "NV.IND.MANF.ZS": "manufacturing_va_pct_gdp",
    "NV.AGR.TOTL.ZS": "agriculture_va_pct_gdp",
    "NE.EXP.GNFS.ZS": "exports_pct_gdp",
    "NE.IMP.GNFS.ZS": "imports_pct_gdp",
    "PX.REX.REER": "real_effective_exchange_rate",
    "FP.CPI.TOTL.ZG": "inflation_pct",
    "DT.DOD.DECT.GN.ZS": "external_debt_pct_gni",
    "BM.GSR.FCTY.CD": "primary_income_payments_usd",
    "BX.GSR.FCTY.CD": "primary_income_receipts_usd",
    "NY.GDP.MKTP.CD": "gdp_usd",
}
API = "https://api.worldbank.org/v2"
OUT = Path(__file__).resolve().parent.parent / "outputs"


def fetch(code: str) -> pd.DataFrame:
    url = f"{API}/country/{';'.join(COUNTRIES)}/indicator/{code}"
    r = requests.get(url, params={"format": "json", "per_page": 20000,
                                  "date": f"{START}:{END}"}, timeout=30)
    r.raise_for_status()
    payload = r.json()
    if len(payload) < 2 or payload[1] is None:
        raise ValueError(f"No data for {code}")
    return pd.DataFrame([
        {"country_iso3": x["countryiso3code"], "year": int(x["date"]),
         "value": x["value"]}
        for x in payload[1] if x["value"] is not None
    ])


def build_panel() -> pd.DataFrame:
    panel = None
    for code, column in INDICATORS.items():
        frame = fetch(code).rename(columns={"value": column})
        panel = frame if panel is None else panel.merge(
            frame, on=["country_iso3", "year"], how="outer")
    panel["country"] = panel["country_iso3"].map(COUNTRIES)
    # Surplus-extraction proxy: net primary income payments, % of GDP.
    panel["net_primary_income_payments_pct_gdp"] = (
        (panel["primary_income_payments_usd"]
         - panel["primary_income_receipts_usd"]) / panel["gdp_usd"] * 100)
    return panel.sort_values(["country_iso3", "year"]).reset_index(drop=True)


def diff_in_diff(panel, outcome, pre, post, treated="CIV", control="GHA"):
    """Mean outcome change, treated minus control. Descriptive DiD."""
    def mean(iso, years):
        s = panel[(panel.country_iso3 == iso)
                  & panel.year.between(*years)][outcome]
        return s.mean(), s.count()
    t_pre, t_pre_n = mean(treated, pre)
    t_post, t_post_n = mean(treated, post)
    c_pre, c_pre_n = mean(control, pre)
    c_post, c_post_n = mean(control, post)
    return {
        "outcome": outcome, "pre": f"{pre[0]}-{pre[1]}",
        "post": f"{post[0]}-{post[1]}",
        "civ_pre": round(t_pre, 3), "civ_post": round(t_post, 3),
        "civ_change": round(t_post - t_pre, 3),
        "gha_pre": round(c_pre, 3), "gha_post": round(c_post, 3),
        "gha_change": round(c_post - c_pre, 3),
        "diff_in_diff": round((t_post - t_pre) - (c_post - c_pre), 3),
        "n_obs": t_pre_n + t_post_n + c_pre_n + c_post_n,
    }


def chart(panel, column, ylabel, filename, vlines=(1994, 2019)):
    fig, ax = plt.subplots(figsize=(9, 5))
    for iso, group in panel.groupby("country_iso3"):
        width = 2.5 if iso in ("CIV", "GHA") else 1.1
        ax.plot(group.year, group[column], label=COUNTRIES[iso],
                linewidth=width, marker="o", ms=2.5)
    for year in vlines:
        ax.axvline(year, color="grey", linestyle="--", linewidth=0.8)
    ax.set_xlabel("Year (dashed: 1994 devaluation, 2019 reform)")
    ax.set_ylabel(ylabel)
    ax.legend(frameon=False, fontsize=8, ncol=3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / filename, dpi=200)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    panel = build_panel()
    panel.to_csv(OUT / "panel.csv", index=False)

    outcomes = ["gdp_per_capita_growth", "exports_pct_gdp",
                "manufacturing_va_pct_gdp", "inflation_pct",
                "fdi_inflows_pct_gdp", "oda_received_pct_gni"]
    rows = []
    for outcome in outcomes:
        rows.append({"event": "1994 CFA devaluation",
                     **diff_in_diff(panel, outcome, (1990, 1993), (1995, 2000))})
        rows.append({"event": "2019-21 WAEMU reform",
                     **diff_in_diff(panel, outcome, (2015, 2019), (2021, 2024))})
    did = pd.DataFrame(rows)
    did.to_csv(OUT / "diff_in_diff_civ_vs_gha.csv", index=False)

    civ = panel[panel.country_iso3 == "CIV"]
    corr = civ[["fdi_inflows_pct_gdp", "oda_received_pct_gni",
                "manufacturing_va_pct_gdp", "gdp_per_capita_growth",
                "net_primary_income_payments_pct_gdp"]].corr().round(3)
    corr.to_csv(OUT / "civ_correlations.csv")

    chart(panel, "oda_received_pct_gni", "Net ODA received (% of GNI)",
          "oda_over_time.png")
    chart(panel, "fdi_inflows_pct_gdp", "FDI net inflows (% of GDP)",
          "fdi_over_time.png")
    chart(panel, "manufacturing_va_pct_gdp",
          "Manufacturing value added (% of GDP)", "manufacturing.png")
    chart(panel, "real_effective_exchange_rate",
          "Real effective exchange rate (2010 = 100)", "reer.png")

    print(f"Panel {len(panel)} rows, {panel.year.min()}-{panel.year.max()}")
    print("\nCIV latest available per indicator:")
    for col in INDICATORS.values():
        s = civ.dropna(subset=[col])
        if len(s):
            last = s.iloc[-1]
            print(f"  {col}: {last[col]:.3f} ({int(last.year)})")
    print("\nDifference-in-differences, CIV vs GHA:")
    print(did.to_string(index=False))
    print("\nCIV correlations (descriptive only):")
    print(corr.to_string())


if __name__ == "__main__":
    main()

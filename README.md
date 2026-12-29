# Côte d'Ivoire, France, and Dependency: Correlation vs. Causation

Research question: To what extent do French FDI, foreign aid, and the
CFA franc monetary union perpetuate dependency dynamics in
Côte d'Ivoire that reflect André Gunder Frank's core–periphery theory?

This repo is the empirical companion to an existing essay on that
question. Its job is to separate three things essays often blur:
patterns consistent with Frank, correlations, and causal evidence.

## Frank's predictions, made testable

1. **Surplus extraction** — profits/interest flow out to the core.
   Proxy: net primary income payments (% of GDP); FDI income debits.
2. **Structural distortion** — primary-commodity exports, weak
   manufacturing. Proxies: manufacturing value added (% GDP),
   export concentration (cocoa/gold/rubber shares).
3. **External dependence** — aid and FDI concentrated in the former
   colonial power. Proxies: France's share of bilateral ODA
   (OECD DAC) and of inward FDI stock (IMF DIP/CDIS).
4. **Monetary constraint** — the CFA peg removes exchange-rate and
   independent monetary policy. Institutional fact + real effective
   exchange rate and inflation comparisons vs. Ghana.

## Why correlation is not enough here

- **Reverse causality:** aid and FDI flow *toward* crises and growth
  opportunities; both directions produce correlation.
- **Omitted variables:** civil conflict (2002–2011), cocoa and oil
  prices, HIPC debt relief, the Ouattara-era reforms, COVID.
- **Selection:** France is not randomly assigned; colonial history
  determines both the "treatment" and the outcome's starting point.

## Causal designs used / proposed

1. **Difference-in-differences, CIV vs. Ghana** (cocoa economy,
   floating cedi, no CFA) around two institutional shocks:
   - 1994: 50% CFA devaluation
   - 2019–21: WAEMU reform — operations account closed and French
     representatives withdrawn, but euro peg and French guarantee
     kept. A partial reform is analytically useful: if outcomes
     don't move, the peg itself, not reserve pooling, is the binding
     constraint — or neither binds much.
   Threats: parallel trends is an assumption, not a fact; Ghana had
   its own shocks (oil from 2010, debt crisis 2022); COVID sits in
   the post-2019 window.
2. **Mechanism / process evidence** for the CFA channel: peg →
   real exchange rate → competitiveness → export structure,
   traced with REER and inflation differentials.
3. **Concentration accounting** for France specifically: shares,
   not just levels. France supplied about 56% of bilateral ODA from
   donor countries, 1990–2024 (OECD DAC via GeoFactbook), and was
   the largest inward FDI investor in 2022 at about 20% of stock
   (IMF), falling behind Italy by 2025 as oil/gas investment rose.
   Concentration that is *falling* complicates a simple dependency
   story and must be reported, not hidden.

## Headline descriptive results (first run, WDI 1990–2025)

- CIV net ODA fell from ~7.5% of GNI (1990–93 mean) to ~1.6%
  (2015–19), with crisis spikes (1994, 2009, 2012). Aid dependence
  in the classic sense has shrunk.
- Manufacturing value added fell from ~16.5% of GDP (1990–93) to
  ~11.4% (1995–2000), recovering to ~12–13% in the 2020s — still
  below its early-1990s share, above Ghana's.
- CIV inflation stayed far below Ghana's in both DiD windows
  (e.g. 2021–24 means 4.3% vs 25.5%): the peg's stability benefit
  is real and any honest Frankian account must price it in.
- FDI inflows and net primary income payments correlate at
  r ≈ 0.90 in CIV — consistent with surplus extraction, but also
  mechanically expected when a larger foreign-owned capital stock
  generates larger income debits. Correlation, not proof.

## How to run

```bash
pip install -r requirements.txt
python src/main.py
```

Outputs: `panel.csv`, `diff_in_diff_civ_vs_gha.csv`,
`civ_correlations.csv`, and charts for ODA, FDI, manufacturing,
and the real effective exchange rate.

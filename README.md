# Stochastic Cost Modeling and Real Options Analysis for Municipal Sewerage Infrastructure Development

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.22899515-blue)](https://doi.org/10.5281/zenodo.22899515)
[![Streamlit App](https://img.shields.io/badge/Streamlit-AIMeCHA%20ROA%20Engine-FF4B4B)](https://aimecha-stochastic-infrastructure-engine-vapprslccx8uhknf2g5mb.streamlit.app/)

Companion repository and documentation for the research paper:

> **Stochastic Cost Modeling and Real Options Analysis for Municipal Sewerage Infrastructure Development: Mitigating Unforeseen Budget Overruns**  
> **Author:** EUR ING Tc. Hazwan B. Hosdi

## Overview

Traditional municipal sewerage infrastructure budgets typically rely on deterministic Bills of Quantities (BQ) paired with a flat 10% static contingency buffer. However, subterranean sewerage works—including deep trenching, gravity sewers, force mains, manholes, pumping stations, and sewage treatment plants (STPs)—face asymmetric subsurface and market risks that frequently trigger budget breaches before operational handover.

This repository supports a continuous-time quantitative framework combining financial engineering and civil infrastructure risk analysis:

* **Estimate at Completion (EAC) Diffusion:** Models total forecasted project cost ($C_t = S_t + K_t$) as a Geometric Brownian Motion (GBM) to capture bidirectional cost-forecast revisions alongside non-decreasing sunk expenditure ($S_t$).
* **First-Passage (Running-Maximum) Breach Risk:** Derives the exact probability of breaching a static budget ceiling at any point over a finite construction horizon $[0, T]$ via the reflection principle for drifted Brownian motion, distinguishing interim burst risk from terminal handover exceedance.
* **Real Options Analysis (ROA) Contingency Benchmark:** Formulates a certainty-equivalent ROA benchmark with value-matching and smooth-pasting free-boundary conditions to evaluate volatility-adjusted contingency thresholds.

## Interactive App & Archive

* **Interactive Streamlit App (AIMeCHA Stochastic Risk & ROA Engine):** [https://aimecha-stochastic-infrastructure-engine-vapprslccx8uhknf2g5mb.streamlit.app/](https://aimecha-stochastic-infrastructure-engine-vapprslccx8uhknf2g5mb.streamlit.app/)
* **Zenodo Archive:** [https://doi.org/10.5281/zenodo.22899515](https://doi.org/10.5281/zenodo.22899515)

## Benchmark Summary ($C_0 = \text{RM } 5,000,000$; $T = 1.5\text{ yrs}$; $\alpha = 10\%$)

| Metric | Scenario A (Greenfield, $\sigma = 0.12, \mu = 0.04$) | Scenario B (Urban Infill, $\sigma = 0.24, \mu = 0.06$) |
| :--- | :---: | :---: |
| Terminal Exceedance Prob. ($P_{\text{term}}$) | 37.69% | 43.45% |
| First-Passage Burst Prob. ($P_{\text{burst}}$) | 62.81% | 78.31% |
| ROA Characteristic Root ($\beta$) | 1.729 | 1.368 |
| Scaled ROA Threshold ($C^*$) | RM 5,080,000 ($1.016\,C_0$) | RM 7,970,000 ($1.594\,C_0$) |
| Implied ROA Markup ($\alpha_{\text{ROA}}$) | 1.6% (RM 80,000) | 59.4% (RM 2,970,000) |

## Data & Confidentiality Note

All numerical case-study inputs in this repository, the manuscript, and the companion Streamlit application are illustrative synthetic benchmarks created for reproducibility and methodological demonstration. No confidential or proprietary employer data or internal project records are included.

## Author

**EUR ING Tc. Hazwan B. Hosdi**  
GitHub: [https://github.com/EUR-ING-Tc-HazwanHosdi](https://github.com/EUR-ING-Tc-HazwanHosdi)

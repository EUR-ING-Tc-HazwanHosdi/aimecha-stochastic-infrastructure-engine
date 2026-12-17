import math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.stats import norm

st.set_page_config(
    page_title="AIMeCHA: Stochastic Cost & ROA Engine",
    page_icon="🏗️",
    layout="wide",
)

st.title("AIMeCHA: Municipal Sewerage Infrastructure Stochastic Risk & ROA Engine")
st.caption(
    "Interactive decision-support prototype modeling Estimate at Completion (EAC) diffusion, "
    "first-passage budget-ceiling breaches, and Real Options contingency benchmarks."
)

# --- Sidebar: Presets & Parameters ---
st.sidebar.header("Simulation Parameters")

preset = st.sidebar.radio(
    "Quick Scenario Preset",
    ["Custom", "Scenario A: Greenfield (σ = 0.12)", "Scenario B: Urban Infill (σ = 0.24)"],
    index=0,
)

defaults = {
    "c0": 5_000_000.0,
    "alpha": 0.10,
    "T": 1.50,
    "mu": 0.05,
    "sigma": 0.20,
    "r": 0.035,
    "delta": 0.020,
}

if preset == "Scenario A: Greenfield (σ = 0.12)":
    defaults.update({"mu": 0.04, "sigma": 0.12, "r": 0.035, "delta": 0.020})
elif preset == "Scenario B: Urban Infill (σ = 0.24)":
    defaults.update({"mu": 0.06, "sigma": 0.24, "r": 0.035, "delta": 0.020})

c0 = st.sidebar.number_input("Baseline BQ CapEx, C₀ (RM)", min_value=100_000.0, value=defaults["c0"], step=250_000.0)
alpha = st.sidebar.slider("Static Contingency Markup, α", min_value=0.0, max_value=0.50, value=defaults["alpha"], step=0.01)
T = st.sidebar.slider("Project Horizon, T (Years)", min_value=0.25, max_value=5.0, value=defaults["T"], step=0.25)
mu = st.sidebar.slider("Expected EAC Drift, μ (/yr)", min_value=-0.05, max_value=0.20, value=defaults["mu"], step=0.005)
sigma = st.sidebar.slider("Subterranean Volatility, σ (/yr)", min_value=0.02, max_value=0.60, value=defaults["sigma"], step=0.01)
r = st.sidebar.slider("Risk-Free Rate, r (/yr)", min_value=0.005, max_value=0.12, value=defaults["r"], step=0.005)
delta = st.sidebar.slider("Delay Opportunity Cost, δ (/yr)", min_value=0.001, max_value=0.10, value=defaults["delta"], step=0.005)

n_paths = st.sidebar.select_slider("Monte Carlo Paths", options=[200, 500, 1000, 2000], value=500)
n_steps = st.sidebar.select_slider("Time Steps", options=[60, 120, 180, 360], value=180)
seed = st.sidebar.number_input("Random Seed", min_value=0, max_value=999_999, value=42, step=1)

# --- Analytical Calculations ---
c_ceiling = (1.0 + alpha) * c0
b = math.log(1.0 + alpha) if (1.0 + alpha) > 0 else 0.0
nu = mu - 0.5 * (sigma ** 2)
sqrt_T = math.sqrt(T)
vol_sqrt_T = sigma * sqrt_T

z_term = (b - nu * T) / vol_sqrt_T
p_term = float(1.0 - norm.cdf(z_term))

# First-passage (running-maximum) probability via reflection principle
z_first = (-b - nu * T) / vol_sqrt_T
exp_arg = (2.0 * nu * b) / (sigma ** 2)
# Guard against overflow in exp for extreme parameter combinations
exp_term = math.exp(min(exp_arg, 50.0))
p_first_passage = float(np.clip(p_term + exp_term * norm.cdf(z_first), 0.0, 1.0))

# ROA characteristic root (positive root > 1 when delta > 0)
drift_ratio = (r - delta) / (sigma ** 2)
discriminant = max((drift_ratio - 0.5) ** 2 + (2.0 * r) / (sigma ** 2), 1e-9)
beta = 0.5 - drift_ratio + math.sqrt(discriminant)

if beta > 1.0:
    # Scaled benchmark threshold from Section 6.3
    c_star_scaled = (beta / (beta - 1.0)) * ((r - delta) / r) * c0
    alpha_roa_scaled = max((c_star_scaled - c0) / c0, 0.0)
    # Canonical unscaled Dixit-Pindyck upper-bound benchmark
    c_star_unscaled = (beta / (beta - 1.0)) * c0
    alpha_roa_unscaled = (c_star_unscaled - c0) / c0
else:
    c_star_scaled = c_ceiling
    alpha_roa_scaled = alpha
    c_star_unscaled = c_ceiling
    alpha_roa_unscaled = alpha

reserve_static = alpha * c0
reserve_roa_scaled = alpha_roa_scaled * c0

# --- Top KPI Row ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Baseline BQ (C₀)", f"RM {c0:,.0f}")
col2.metric(f"Static Ceiling ({alpha*100:.1f}%)", f"RM {c_ceiling:,.0f}", f"+RM {reserve_static:,.0f} buffer")
col3.metric("First-Passage Burst Prob.", f"{p_first_passage*100:.1f}%", f"Terminal: {p_term*100:.1f}%")
col4.metric("ROA Scaled Benchmark", f"RM {c_star_scaled:,.0f}", f"Markup: {alpha_roa_scaled*100:.1f}% (β = {beta:.3f})")

# --- Monte Carlo Simulation of EAC Paths ---
rng = np.random.default_rng(int(seed))
dt = T / n_steps
time_grid = np.linspace(0.0, T, n_steps + 1)

shocks = rng.standard_normal((n_paths, n_steps))
log_increments = nu * dt + sigma * math.sqrt(dt) * shocks
log_paths = np.hstack([np.zeros((n_paths, 1)), np.cumsum(log_increments, axis=1)])
eac_paths = c0 * np.exp(log_paths)

mean_path = np.mean(eac_paths, axis=0)
p90_path = np.percentile(eac_paths, 90, axis=0)
mc_first_passage = float(np.mean(np.max(eac_paths, axis=1) > c_ceiling))

fig = go.Figure()

sample_count = min(n_paths, 60)
for i in range(sample_count):
    fig.add_trace(
        go.Scatter(
            x=time_grid,
            y=eac_paths[i],
            mode="lines",
            line=dict(width=1, color="rgba(70, 130, 180, 0.18)"),
            showlegend=(i == 0),
            name="Sample EAC Paths",
        )
    )

fig.add_trace(
    go.Scatter(
        x=time_grid,
        y=mean_path,
        mode="lines",
        line=dict(width=3, color="#E67E22"),
        name="Mean EAC Trajectory",
    )
)
fig.add_trace(
    go.Scatter(
        x=time_grid,
        y=p90_path,
        mode="lines",
        line=dict(width=2, dash="dot", color="#8E44AD"),
        name="90th Percentile Path",
    )
)
fig.add_hline(
    y=c_ceiling,
    line_dash="dash",
    line_color="#C0392B",
    annotation_text=f"Static Ceiling: RM {c_ceiling:,.0f}",
    annotation_position="top left",
)
fig.add_hline(
    y=c_star_scaled,
    line_dash="dashdot",
    line_color="#1E8449",
    annotation_text=f"ROA Scaled Threshold: RM {c_star_scaled:,.0f}",
    annotation_position="bottom right",
)

fig.update_layout(
    title="Simulated Estimate at Completion (EAC) Trajectories vs. Budget Thresholds",
    xaxis_title="Project Horizon (Years)",
    yaxis_title="Forecasted Cost, Cₜ (RM)",
    height=460,
)
st.plotly_chart(fig, use_container_width=True)

# --- Strategy Comparison Table ---
st.subheader("Contingency Strategy Comparison")
comp_df = pd.DataFrame(
    [
        {
            "Strategy": f"Static Flat Buffer ({alpha*100:.1f}%)",
            "Threshold / Ceiling": f"RM {c_ceiling:,.0f}",
            "Reserve Amount": f"RM {reserve_static:,.0f}",
            "Analytical Burst Prob. [0, T]": f"{p_first_passage*100:.1f}%",
            "MC Burst Prob. [0, T]": f"{mc_first_passage*100:.1f}%",
            "Deployment Style": "Fixed upfront/nominal ceiling; rigid breach trigger",
        },
        {
            "Strategy": f"ROA Scaled Benchmark ({alpha_roa_scaled*100:.1f}%)",
            "Threshold / Ceiling": f"RM {c_star_scaled:,.0f}",
            "Reserve Amount": f"RM {reserve_roa_scaled:,.0f}",
            "Analytical Burst Prob. [0, T]": "— (Trigger benchmark)",
            "MC Burst Prob. [0, T]": "—",
            "Deployment Style": "Volatility-scaled threshold; intended for staged tranches",
        },
        {
            "Strategy": f"Perpetual Dixit–Pindyck Upper Bound ({alpha_roa_unscaled*100:.1f}%)",
            "Threshold / Ceiling": f"RM {c_star_unscaled:,.0f}",
            "Reserve Amount": f"RM {max(c_star_unscaled - c0, 0):,.0f}",
            "Analytical Burst Prob. [0, T]": "— (Infinite-horizon bound)",
            "MC Burst Prob. [0, T]": "—",
            "Deployment Style": "Conservative perpetual benchmark (no finite-T decay)",
        },
    ]
)
st.dataframe(comp_df, use_container_width=True, hide_index=True)

st.info(
    "Note: This tool models Estimate at Completion (EAC) paths and analytical/Monte Carlo risk metrics "
    "for research and scenario exploration; it does not model debt covenants, contractor cash-flow schedules, "
    "or statutory handover outcomes."
)

"""Streamlit-in-Snowflake (SiS) Reference App for FLASH Portfolio Survival Triage."""
from __future__ import annotations

import json
import streamlit as st
from snowflake.snowpark.context import get_active_session

st.set_page_config(page_title="FLASH Portfolio Triage on Snowflake", layout="wide")
st.title("FLASH Venture Intelligence — Portfolio Survival Triage")
st.caption("Deterministic CAMP x RALT diagnostics invoked from Snowflake via External Access Integration.")

session = get_active_session()

col1, col2, col3 = st.columns(3)
stage = col1.selectbox("Stage", ["pre_seed", "seed", "series_a", "series_b"], index=1)
sector = col2.selectbox("Sector", ["ai_infra", "b2b_saas", "fintech", "dev_tools", "deep_tech", "consumer", "marketplace"], index=0)
corridor = col3.selectbox("Corridor", ["US", "JP", "HK", "IN"], index=0)

c4, c5, c6, c7 = st.columns(4)
cash_usd = c4.number_input("Cash (USD)", min_value=0.0, value=1_800_000.0, step=100_000.0)
monthly_burn_usd = c5.number_input("Monthly Burn (USD)", min_value=0.0, value=140_000.0, step=10_000.0)
monthly_revenue_usd = c6.number_input("Monthly Revenue (USD)", min_value=0.0, value=45_000.0, step=5_000.0)
monthly_growth_pct = c7.number_input("Monthly Growth (%)", min_value=-80.0, max_value=200.0, value=14.0, step=1.0)

if st.button("Run Deterministic Survival Diagnostic", type="primary"):
    row = session.sql(
        """
        SELECT FLASH_INTELLIGENCE.DIAGNOSTICS.FLASH_SIMULATE_RUNWAY_SURVIVAL(?, ?, ?, ?, ?, ?, ?) AS diagnostic
        """,
        params=[stage, sector, corridor, cash_usd, monthly_burn_usd, monthly_revenue_usd, monthly_growth_pct],
    ).collect()[0]
    result = json.loads(row["DIAGNOSTIC"]) if isinstance(row["DIAGNOSTIC"], str) else row["DIAGNOSTIC"]
    st.json(result)

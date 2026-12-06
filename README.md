# FLASH Venture Intelligence — Snowflake AI Data Cloud Connector

Official Snowflake External Access Integration, Snowpark Python UDFs, and Streamlit-in-Snowflake reference kit connecting Snowflake portfolio tables directly to the **FLASH Venture Intelligence** MCP endpoint (`https://api.flash.zone/mcp`).

## Capabilities
- **Deterministic Runway Survival Simulation (`simulate_runway_survival`)**: 12/18/24-month survival probabilities, zero-cash date, burn multiple, and 1,000-path fixed-seed Monte Carlo runway confidence bands across US, JP, HK, and IN corridors.
- **Peer Burn-Multiple Calibration (`benchmark_burn_decile`)**: Continuous percentiles, D1–D10 deciles, and efficiency tiers calibrated by stage, sector, and corridor.
- **CAMP × RALT Capital-Readiness Scoring (`score_company_readiness`)**: Structured readiness bands with explicit input provenance tracking.
- **Zero External Dependencies**: `connector.py` uses Python's standard library only so it runs unmodified inside Snowpark Python UDFs and local pipelines.
- **Zero Data Retention**: Stateless, read-only JSON-RPC 2.0 calls under strict workspace isolation ([Trust & Security Center](https://flash.zone/trust)).

## Quick Start

### 1. Run Live Integration Tests Locally
```bash
python3 -m unittest test_connector.py -v
```

### 2. Deploy Snowpark Python UDFs in Snowflake
Run `snowflake/setup_external_access.sql` in a Snowflake worksheet (requires `CREATE INTEGRATION` privilege for the egress `NETWORK RULE` targeting `api.flash.zone:443`):
```sql
SELECT
  company_id,
  FLASH_INTELLIGENCE.DIAGNOSTICS.FLASH_SIMULATE_RUNWAY_SURVIVAL(
    stage, sector, corridor, cash_usd, monthly_burn_usd, monthly_revenue_usd, monthly_growth_pct
  ) AS survival_diagnostic
FROM PORTFOLIO_COMPANIES;
```

### 3. Optional: Streamlit-in-Snowflake Triage App
Upload `snowflake/streamlit_portfolio_triage.py` to Streamlit-in-Snowflake to run interactive portfolio stress tests directly inside your Snowflake account.

## Links
- Platform: https://flash.zone
- Trust & Governance: https://flash.zone/trust
- Live MCP Endpoint: https://api.flash.zone/mcp
- Official MCP Registry: `io.github.Flashintelligence/flash-venture-intelligence`

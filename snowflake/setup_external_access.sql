-- FLASH Venture Intelligence — Snowflake External Access Integration & Snowpark Python UDFs
-- Connects Snowflake SQL / Cortex / Streamlit workloads directly to https://api.flash.zone/mcp
-- Zero data retention: stateless deterministic scoring, read-only tool calls.

CREATE DATABASE IF NOT EXISTS FLASH_INTELLIGENCE;
CREATE SCHEMA IF NOT EXISTS FLASH_INTELLIGENCE.DIAGNOSTICS;
USE SCHEMA FLASH_INTELLIGENCE.DIAGNOSTICS;

-- 1. Network rule allowing HTTPS egress strictly to api.flash.zone
CREATE OR REPLACE NETWORK RULE flash_mcp_network_rule
  MODE = EGRESS
  TYPE = HOST_PORT
  VALUE_LIST = ('api.flash.zone:443');

-- 2. External Access Integration (requires ACCOUNTADMIN or CREATE INTEGRATION privilege)
CREATE OR REPLACE EXTERNAL ACCESS INTEGRATION flash_mcp_access_integration
  ALLOWED_NETWORK_RULES = (flash_mcp_network_rule)
  ENABLED = TRUE;

-- 3. Snowpark Python UDF: Deterministic Runway Survival Simulation
CREATE OR REPLACE FUNCTION FLASH_SIMULATE_RUNWAY_SURVIVAL(
    stage STRING,
    sector STRING,
    corridor STRING,
    cash_usd FLOAT,
    monthly_burn_usd FLOAT,
    monthly_revenue_usd FLOAT,
    monthly_growth_pct FLOAT
)
RETURNS VARIANT
LANGUAGE PYTHON
RUNTIME_VERSION = 3.11
HANDLER = 'run'
EXTERNAL_ACCESS_INTEGRATIONS = (flash_mcp_access_integration)
AS
$$
import json, urllib.request

def run(stage, sector, corridor, cash_usd, monthly_burn_usd, monthly_revenue_usd, monthly_growth_pct):
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "simulate_runway_survival",
            "arguments": {
                "stage": stage,
                "sector": sector,
                "corridor": corridor,
                "cash_usd": float(cash_usd),
                "monthly_burn_usd": float(monthly_burn_usd),
                "monthly_revenue_usd": float(monthly_revenue_usd),
                "monthly_growth_pct": float(monthly_growth_pct),
            },
        },
    }
    req = urllib.request.Request(
        "https://api.flash.zone/mcp",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        res = json.loads(resp.read().decode("utf-8")).get("result", {})
    if isinstance(res.get("structuredContent"), dict):
        return res["structuredContent"]
    for item in res.get("content", []):
        if item.get("type") == "text":
            return json.loads(item["text"])
    return res
$$;

-- 4. Snowpark Python UDF: Burn-Multiple Peer Decile Calibration
CREATE OR REPLACE FUNCTION FLASH_BENCHMARK_BURN_DECILE(
    stage STRING,
    sector STRING,
    corridor STRING,
    burn_multiple FLOAT,
    gross_margin_pct FLOAT,
    nrr_pct FLOAT
)
RETURNS VARIANT
LANGUAGE PYTHON
RUNTIME_VERSION = 3.11
HANDLER = 'run'
EXTERNAL_ACCESS_INTEGRATIONS = (flash_mcp_access_integration)
AS
$$
import json, urllib.request

def run(stage, sector, corridor, burn_multiple, gross_margin_pct, nrr_pct):
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "benchmark_burn_decile",
            "arguments": {
                "stage": stage,
                "sector": sector,
                "corridor": corridor,
                "burn_multiple": float(burn_multiple),
                "gross_margin_pct": float(gross_margin_pct),
                "nrr_pct": float(nrr_pct),
            },
        },
    }
    req = urllib.request.Request(
        "https://api.flash.zone/mcp",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        res = json.loads(resp.read().decode("utf-8")).get("result", {})
    if isinstance(res.get("structuredContent"), dict):
        return res["structuredContent"]
    for item in res.get("content", []):
        if item.get("type") == "text":
            return json.loads(item["text"])
    return res
$$;

-- 5. Example Portfolio Query
-- SELECT
--   company_id,
--   FLASH_SIMULATE_RUNWAY_SURVIVAL(stage, sector, corridor, cash_usd, monthly_burn_usd, monthly_revenue_usd, monthly_growth_pct) AS survival_diagnostic
-- FROM PORTFOLIO_COMPANIES;

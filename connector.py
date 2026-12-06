"""FLASH Venture Intelligence — Snowflake AI Data Cloud Connector.

Zero-dependency Python client for the FLASH Streamable HTTP JSON-RPC 2.0 MCP
endpoint (https://api.flash.zone/mcp), designed to run identically inside
Snowpark Python UDFs (via Snowflake External Access Integration), Cortex
tool workflows, and local Python pipelines.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

DEFAULT_ENDPOINT = "https://api.flash.zone/mcp"
VALID_STAGES = frozenset({"pre_seed", "seed", "series_a", "series_b"})
VALID_SECTORS = frozenset({
    "ai_infra", "b2b_saas", "fintech", "dev_tools", "deep_tech", "consumer", "marketplace",
})
VALID_CORRIDORS = frozenset({"US", "JP", "HK", "IN"})


class FlashMcpError(RuntimeError):
    """Raised when the FLASH MCP endpoint returns an HTTP or JSON-RPC error."""


class FlashMcpClient:
    """Stateless client for https://api.flash.zone/mcp."""

    def __init__(
        self,
        endpoint: str | None = None,
        timeout: float = 20.0,
        bearer_token: str | None = None,
    ) -> None:
        self.endpoint = (endpoint or os.environ.get("FLASH_MCP_ENDPOINT") or DEFAULT_ENDPOINT).strip()
        self.timeout = float(timeout)
        self.bearer_token = bearer_token if bearer_token is not None else os.environ.get("FLASH_MCP_TOKEN")
        self._req_id = 0

    def _rpc(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        self._req_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": self._req_id,
            "method": method,
            "params": params,
        }
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "flash-snowflake-connector/1.0.0",
        }
        if self.bearer_token:
            headers["Authorization"] = f"Bearer {self.bearer_token}"

        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise FlashMcpError(f"HTTP {exc.code} from {self.endpoint}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise FlashMcpError(f"Network error calling {self.endpoint}: {exc.reason}") from exc

        body = json.loads(raw)
        if "error" in body and body["error"] is not None:
            raise FlashMcpError(f"JSON-RPC error: {body['error']}")
        return body.get("result", {})

    def _call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        result = self._rpc("tools/call", {"name": name, "arguments": arguments})
        if result.get("isError"):
            raise FlashMcpError(f"MCP tool {name} returned error: {result}")
        if isinstance(result.get("structuredContent"), dict):
            return result["structuredContent"]
        for item in result.get("content", []):
            if isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text", "")
                try:
                    parsed = json.loads(text)
                    if isinstance(parsed, dict):
                        return parsed
                except json.JSONDecodeError:
                    return {"raw_text": text}
        return result

    @staticmethod
    def _validate_enum(stage: str, sector: str, corridor: str) -> None:
        if stage not in VALID_STAGES:
            raise ValueError(f"Invalid stage {stage!r}; expected one of {sorted(VALID_STAGES)}")
        if sector not in VALID_SECTORS:
            raise ValueError(f"Invalid sector {sector!r}; expected one of {sorted(VALID_SECTORS)}")
        if corridor not in VALID_CORRIDORS:
            raise ValueError(f"Invalid corridor {corridor!r}; expected one of {sorted(VALID_CORRIDORS)}")

    def list_tools(self) -> list[dict[str, Any]]:
        result = self._rpc("tools/list", {})
        return list(result.get("tools", []))

    def simulate_runway_survival(
        self,
        *,
        stage: str,
        sector: str,
        corridor: str,
        cash_usd: float,
        monthly_burn_usd: float,
        monthly_revenue_usd: float,
        monthly_growth_pct: float,
        reference_date: str | None = None,
    ) -> dict[str, Any]:
        self._validate_enum(stage, sector, corridor)
        args: dict[str, Any] = {
            "stage": stage,
            "sector": sector,
            "corridor": corridor,
            "cash_usd": float(cash_usd),
            "monthly_burn_usd": float(monthly_burn_usd),
            "monthly_revenue_usd": float(monthly_revenue_usd),
            "monthly_growth_pct": float(monthly_growth_pct),
        }
        if reference_date:
            args["reference_date"] = reference_date
        return self._call_tool("simulate_runway_survival", args)

    def benchmark_burn_decile(
        self,
        *,
        stage: str,
        sector: str,
        corridor: str,
        burn_multiple: float,
        gross_margin_pct: float,
        nrr_pct: float,
    ) -> dict[str, Any]:
        self._validate_enum(stage, sector, corridor)
        return self._call_tool(
            "benchmark_burn_decile",
            {
                "stage": stage,
                "sector": sector,
                "corridor": corridor,
                "burn_multiple": float(burn_multiple),
                "gross_margin_pct": float(gross_margin_pct),
                "nrr_pct": float(nrr_pct),
            },
        )

    def score_company_readiness(
        self,
        *,
        stage: str,
        sector: str,
        corridor: str,
        **metrics: Any,
    ) -> dict[str, Any]:
        self._validate_enum(stage, sector, corridor)
        args: dict[str, Any] = {"stage": stage, "sector": sector, "corridor": corridor}
        args.update({k: v for k, v in metrics.items() if v is not None})
        return self._call_tool("score_company_readiness", args)

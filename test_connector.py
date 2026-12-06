"""Live & unit test suite for flash-snowflake-connector against https://api.flash.zone/mcp."""
from __future__ import annotations

import unittest
from connector import FlashMcpClient


class FlashSnowflakeConnectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = FlashMcpClient()

    def test_01_validates_invalid_enums_offline(self) -> None:
        with self.assertRaises(ValueError):
            self.client.simulate_runway_survival(
                stage="invalid_stage",
                sector="ai_infra",
                corridor="US",
                cash_usd=1_000_000,
                monthly_burn_usd=80_000,
                monthly_revenue_usd=20_000,
                monthly_growth_pct=10,
            )

    def test_02_live_list_tools(self) -> None:
        tools = self.client.list_tools()
        names = {t["name"] for t in tools}
        self.assertTrue(
            {"simulate_runway_survival", "benchmark_burn_decile", "score_company_readiness"}.issubset(names),
            f"Unexpected MCP tools: {names}",
        )

    def test_03_live_simulate_runway_survival(self) -> None:
        res = self.client.simulate_runway_survival(
            stage="seed",
            sector="ai_infra",
            corridor="US",
            cash_usd=2_200_000,
            monthly_burn_usd=145_000,
            monthly_revenue_usd=48_000,
            monthly_growth_pct=15,
            reference_date="2026-12-06",
        )
        self.assertIsInstance(res, dict)
        self.assertTrue(len(res) > 0, "Empty response from simulate_runway_survival")

    def test_04_live_benchmark_burn_decile(self) -> None:
        res = self.client.benchmark_burn_decile(
            stage="series_a",
            sector="b2b_saas",
            corridor="US",
            burn_multiple=1.6,
            gross_margin_pct=78.0,
            nrr_pct=118.0,
        )
        self.assertIsInstance(res, dict)
        self.assertTrue(len(res) > 0, "Empty response from benchmark_burn_decile")

    def test_05_live_score_company_readiness(self) -> None:
        res = self.client.score_company_readiness(
            stage="seed",
            sector="dev_tools",
            corridor="US",
            cash_usd=1_900_000,
            monthly_burn_usd=110_000,
            monthly_revenue_usd=35_000,
            monthly_growth_pct=12,
            gross_margin_pct=82.0,
            nrr_pct=115.0,
            burn_multiple=1.8,
            headcount_fte=9,
            has_board_reporting=True,
        )
        self.assertIsInstance(res, dict)
        self.assertTrue(len(res) > 0, "Empty response from score_company_readiness")


if __name__ == "__main__":
    unittest.main(verbosity=2)

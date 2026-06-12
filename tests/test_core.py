from __future__ import annotations

import unittest
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

from argus_mcp import core


@dataclass
class FakeSiteResult:
    name: str
    url: str
    found: bool
    status: int | None
    error: str | None = None
    username: str = ""


@dataclass
class FakeGroundedResult:
    category: str
    query: str
    summary: str
    sources: list[dict]
    error: str | None = None


class CoreTests(unittest.TestCase):
    def test_enumerate_username_requires_authorization(self) -> None:
        result = core.enumerate_username("lachy")
        self.assertFalse(result["ok"])
        self.assertIn("authorized=true", result["error"])

    def test_enumerate_username_returns_hits(self) -> None:
        fake_results = [
            FakeSiteResult("GitHub", "https://github.com/lachy", True, 200, username="lachy"),
            FakeSiteResult("Reddit", "https://reddit.com/user/lachy", False, 404, username="lachy"),
        ]

        with patch.object(core, "_clean_identity", return_value=({"username": "lachy", "name": "", "email": "", "phone": "", "location": ""}, [])), \
             patch.object(core, "_check_username", return_value=fake_results):
            result = core.enumerate_username(" @Lachy ", authorized=True)

        self.assertTrue(result["ok"])
        self.assertEqual(result["username"], "lachy")
        self.assertEqual(result["platforms_checked"], 2)
        self.assertEqual(result["found_count"], 1)
        self.assertEqual(result["hits"][0]["name"], "GitHub")
        self.assertEqual(result["sites"], result["hits"])

    def test_run_full_scan_skips_live_intel_without_key(self) -> None:
        fake_results = [
            FakeSiteResult("GitHub", "https://github.com/lachy", True, 200, username="lachy"),
        ]

        with patch.object(core, "_clean_identity", return_value=({"username": "lachy", "name": "", "email": "", "phone": "", "location": ""}, [])), \
             patch.object(core, "_check_username", return_value=fake_results):
            result = core.run_full_scan(
                authorized=True,
                username="lachy",
                include_username_variants=False,
            )

        self.assertTrue(result["ok"])
        self.assertEqual(result["subject"], "lachy")
        self.assertEqual(result["enumeration"]["found_count"], 1)
        self.assertEqual(result["search_backend"], "skipped")
        self.assertEqual(result["risk"]["profiles_found"], 1)
        self.assertTrue(any("No Gemini API key" in warning for warning in result["warnings"]))

    def test_generate_report_uses_scan_result_payload(self) -> None:
        captured = {}

        def fake_write_reports(subject, sites, grounded, out_dir):
            captured["subject"] = subject
            captured["sites"] = sites
            captured["grounded"] = grounded
            captured["out_dir"] = out_dir
            return {"html": out_dir / "report.html", "json": out_dir / "report.json"}

        scan_result = {
            "subject": "lachy",
            "enumeration": {
                "sites": [
                    {
                        "name": "GitHub",
                        "url": "https://github.com/lachy",
                        "found": True,
                        "status": 200,
                        "username": "lachy",
                    }
                ]
            },
            "grounded": [
                {
                    "category": "Email address mentions",
                    "query": '"lachy@example.com"',
                    "summary": "No notable exposure.",
                    "sources": [],
                    "error": None,
                }
            ],
        }

        with patch.object(core, "_site_result_class", return_value=FakeSiteResult), \
             patch.object(core, "_grounded_result_class", return_value=FakeGroundedResult), \
             patch.object(core, "_write_reports", side_effect=fake_write_reports):
            result = core.generate_report(scan_result, output_dir="out")

        self.assertTrue(result["ok"])
        self.assertEqual(captured["subject"], "lachy")
        self.assertEqual(captured["sites"][0].name, "GitHub")
        self.assertEqual(captured["grounded"][0].category, "Email address mentions")
        self.assertEqual(captured["out_dir"], Path("out"))
        self.assertEqual(result["html_path"], "out\\report.html")


if __name__ == "__main__":
    unittest.main()

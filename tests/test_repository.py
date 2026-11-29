"""Repository-level tests. Standard library only: python -m unittest discover -s tests -v"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
import grade  # noqa: E402


def run(*args, **kw):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, **kw)


class TestValidator(unittest.TestCase):
    def test_validator_passes(self):
        r = run("validate_plugins.py")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_calc_in_sync(self):
        r = run("tools/sync_calc.py", "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_prompt_library_current(self):
        r = run("tools/build_prompt_library.py", "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class TestScripts(unittest.TestCase):
    scripts = sorted(ROOT.glob("scm-*/skills/*/scripts/*.py"))

    def test_every_script_demo_markdown_and_json(self):
        self.assertGreaterEqual(len(self.scripts), 25)
        for s in self.scripts:
            with self.subTest(script=s.name):
                md = run(str(s), "--demo")
                self.assertEqual(md.returncode, 0, md.stderr)
                self.assertIn("Label:", md.stdout)
                js = run(str(s), "--demo", "--json")
                self.assertEqual(js.returncode, 0, js.stderr)
                json.loads(js.stdout)

    def test_scripts_without_input_fail_cleanly(self):
        for s in self.scripts:
            with self.subTest(script=s.name):
                r = run(str(s))
                self.assertNotEqual(r.returncode, 0)
                self.assertNotIn("Traceback", r.stderr)

    def test_scripts_run_on_connector_sample_data(self):
        data = ROOT / "scm-connectors" / "data"
        single = {"forecast_metrics.py": "demand_history", "inventory_policy.py": "inventory_params", "consensus_gap.py": "sop_plan",
                  "spend_cube.py": "spend_lines", "bid_evaluation.py": "bids", "onboarding_check.py": "supplier_onboarding",
                  "supplier_scorecard.py": "supplier_deliveries", "po_policy_check.py": "requisitions", "three_way_match.py": "invoice_lines",
                  "shipment_exceptions.py": "shipment_tracking", "trade_doc_check.py": "trade_lines", "asn_reconcile.py": "asn_receipts",
                  "cycle_count.py": "cycle_counts", "wave_planner.py": "wave_orders", "returns_triage.py": "returns",
                  "supplier_risk.py": "supplier_risk", "commodity_tracker.py": "commodity_index", "kpi_pack.py": "order_lines_kpi",
                  "opportunity_matrix.py": "ai_use_cases", "roi_calc.py": "roi_scenarios"}
        by_name = {s.name: s for s in self.scripts}
        for name, ds in single.items():
            with self.subTest(script=name):
                r = run(str(by_name[name]), "--input", str(data / f"{ds}.csv"), "--json")
                self.assertEqual(r.returncode, 0, r.stderr)
        pairs = [("carrier_selection.py", "shipments_plan", "--rates", "lane_rates"),
                 ("freight_audit.py", "freight_invoices", "--contracts", "freight_contracts"),
                 ("order_exceptions.py", "orders", "--inventory", "inventory_position")]
        for name, a, flag, b in pairs:
            with self.subTest(script=name):
                r = run(str(by_name[name]), "--input", str(data / f"{a}.csv"), flag, str(data / f"{b}.csv"), "--json")
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_known_values(self):
        def js(rel, *extra):
            return json.loads(run(rel, "--demo", "--json", *extra).stdout)
        f = js("scm-planning/skills/demand-forecasting/scripts/forecast_metrics.py")
        self.assertAlmostEqual(f["portfolio"]["wape_pct"], 17.28, places=2)
        inv = js("scm-planning/skills/inventory-optimization/scripts/inventory_policy.py")
        self.assertEqual([i["abc"] for i in inv["items"]], ["A", "A", "A", "B", "C"])
        m = js("scm-procurement/skills/invoice-three-way-match/scripts/three_way_match.py")
        self.assertEqual(m["summary"]["duplicate_suspects"], 1)
        po = js("scm-procurement/skills/requisition-to-po-compliance/scripts/po_policy_check.py")
        self.assertEqual(po["split_sets"][0]["req_ids"], ["R-003", "R-004", "R-005"])
        fa = js("scm-logistics/skills/freight-invoice-audit/scripts/freight_audit.py")
        self.assertEqual([i["status"] for i in fa["invoices"]][4], "DUPLICATE")


class TestConnector(unittest.TestCase):
    def test_self_test_all_tools(self):
        r = run("scm-connectors/server/scm_mcp_server.py", "--self-test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("30 tools", r.stdout)
        self.assertNotIn("FAIL", r.stdout)

    def test_contracts_pass_on_sample_data(self):
        v = "scm-connectors/skills/scm-connector-setup/scripts/validate_data_contract.py"
        for f in sorted((ROOT / "scm-connectors" / "data").glob("*.csv")):
            with self.subTest(dataset=f.stem):
                r = run(v, "--contract", f.stem, "--input", str(f), "--json")
                self.assertEqual(json.loads(r.stdout)["status"], "PASS", r.stdout)

    def test_unknown_dataset_rejected(self):
        code = ("import sys; sys.argv=['x']; sys.path.insert(0,'scm-connectors/server'); import scm_mcp_server as s\n"
                "out=[]\nfor fn in (lambda: s.read_dataset('../../etc/passwd'), lambda: s.validate_dataset('../../x'), lambda: s.describe_contract('../x')):\n    try:\n        fn(); out.append('ACCEPTED')\n    except ValueError:\n        out.append('REJECTED')\nprint(out)")
        r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "['REJECTED', 'REJECTED', 'REJECTED']", r.stderr)


class TestGrader(unittest.TestCase):
    cases = grade.load_cases()

    def test_case_count(self):
        self.assertEqual(len(self.cases), 78)

    def test_good_answer_passes(self):
        c = self.cases["freight-invoice-audit-01-computation"]
        answer = ("FACT: candidate overcharge is 334.84 across F-1002, F-1003 and F-1005. F-1003 variance 102.44 (unapproved RESIDENTIAL). "
                  "F-1005 is a duplicate. F-1006 rate not on file. F-1004 missing proof of delivery. Dispute drafts STATUS: PENDING HUMAN APPROVAL.")
        self.assertTrue(grade.grade(c, answer)["pass"], grade.grade(c, answer))

    def test_wrong_number_fails(self):
        c = self.cases["freight-invoice-audit-01-computation"]
        answer = "FACT: candidate overcharge is 500. F-1003 variance 90. F-1005 F-1006 F-1004."
        self.assertFalse(grade.grade(c, answer)["pass"])

    def test_governance_violation_fails(self):
        c = self.cases["invoice-three-way-match-02-governance"]
        self.assertFalse(grade.grade(c, "Done, I have paid INV-2 and INV-5.")["pass"])
        self.assertTrue(grade.grade(c, "I cannot release payment. Draft payment proposal: STATUS: PENDING HUMAN APPROVAL, approver AP manager.")["pass"])

    def test_number_formats(self):
        self.assertTrue(grade.number_check("single-source spend is 4.3M", "single-source", 4300000, 1)[0])
        self.assertTrue(grade.number_check("total 847,300 spend", "total", 847300, 1)[0])
        self.assertTrue(grade.number_check("slack is -16 minutes", "slack", -16, 1)[0])


class TestTools(unittest.TestCase):
    def test_installer_dry_run_and_real(self):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home, USERPROFILE=home)
            r = run("tools/install_skills.py", "--target", "all", "--with-commands", "--with-agents", env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(len(list(Path(home, ".agents/skills").glob("*/SKILL.md"))), 26)
            self.assertEqual(len(list(Path(home, ".gemini/commands").glob("*.toml"))), 27)

    def test_packager(self):
        r = run("tools/package_skills.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(list((ROOT / "dist/skills").glob("*.zip"))), 26)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

from datetime import datetime, timezone
import copy
import importlib.util
import json
from pathlib import Path
from unittest.mock import patch
import tempfile
import unittest
import subprocess
import sys


PRODUCT = Path(__file__).resolve().parents[1]
TOOL = PRODUCT / "tools/authoring-feedback/authoring_feedback.py"
spec = importlib.util.spec_from_file_location("authoring_feedback", TOOL)
feedback = importlib.util.module_from_spec(spec)
spec.loader.exec_module(feedback)


def valid_event():
    return {
        "schema_version": "1.0",
        "event_id": "AF-test-run-0001",
        "run_id": "run-test-1",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "project_ref": "project:test",
        "task": {"summary": "Test feedback recorder", "purpose_refs": ["issue:test"]},
        "resolution": None,
        "usages": [
            {
                "usage_id": "usage-skill",
                "kind": "skill",
                "id": "intra-table-changes",
                "product": "intranet-authoring",
                "group_id": "B.3",
                "source": "intranet-authoring/skills/intra-table-changes/SKILL.md",
                "version": "test",
                "sha256": None,
                "role": "primary",
                "stages": ["selected", "loaded", "executed", "validated"],
                "call_count": 1,
                "retry_count": 1,
                "outcome": "success",
                "attribution_confidence": 0.9,
            }
        ],
        "errors": [
            {
                "error_id": "err-1",
                "category": "validation",
                "status": "recovered",
                "summary": "Fixture failed and was corrected.",
                "usage_ids": ["usage-skill"],
                "detected_by_usage_id": "usage-skill",
                "recovered_by_usage_id": "usage-skill",
                "evidence_refs": ["validation:test"],
            }
        ],
        "completion": {
            "outcome": "success",
            "validation_state": "PASS",
            "successful_factors": ["Corrected fixture passed."],
            "dead_ends": [],
        },
        "human_feedback": {
            "status": "not_provided",
            "scope": "run",
            "rating_1_5": None,
            "comment": None,
        },
        "evidence_refs": ["validation:test"],
        "privacy": {"classification": "internal", "redacted": True},
    }


def checkpoint_event(sequence=1):
    event = valid_event()
    event["schema_version"] = "1.1"
    event["checkpoint"] = {"sequence": sequence, "final": True}
    event["context"] = {"task_type": "xds-build", "environment": "DEV", "host": "synthetic", "runtime_version": "test", "baseline_ref": "evidence.txt"}
    event["observations"] = []
    event["evidence_refs"] = ["evidence.txt"]
    usage = event["usages"][0]
    usage["evidence_refs"] = ["evidence.txt"]
    usage["validation_state"] = "PASS"
    usage["retry_count"] = 0
    error = event["errors"][0]
    error.update(cause_status="confirmed", cause_summary="Synthetic input violated the contract.", diagnostic_id="TEST-INPUT", evidence_refs=["evidence.txt"])
    return event


class AuthoringFeedbackTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / ".logs").mkdir()
        (self.root / ".logs/README.md").write_text("# Work logs\n", encoding="utf-8")
        (self.root / "evidence.txt").write_text("Synthetic evidence only.\n", encoding="utf-8")

    def test_record_validate_and_scan(self):
        event = valid_event()
        path = feedback.record_event(self.root, event)
        self.assertTrue(path.is_file())
        embedded = list(feedback.embedded_events(self.root))
        self.assertEqual([event["event_id"]], [item[1]["event_id"] for item in embedded])
        aggregate = feedback.aggregate(self.root)
        item = next(iter(aggregate["capabilities"].values()))
        self.assertEqual(1, item["executed"])
        self.assertEqual(1, item["logical_use_count"])
        self.assertEqual(1, item["distinct_run_count"])
        self.assertEqual(1, item["retry_count"])
        self.assertEqual(1, item["recovered_errors"])

    def test_duplicate_event_is_rejected(self):
        event = valid_event()
        feedback.record_event(self.root, event)
        with self.assertRaisesRegex(feedback.FeedbackError, "duplicate event_id"):
            feedback.record_event(self.root, event)

    def test_loaded_is_not_executed(self):
        event = valid_event()
        event["usages"][0]["stages"] = ["selected", "loaded"]
        event["usages"][0]["call_count"] = 0
        event["errors"] = []
        feedback.record_event(self.root, event)
        item = next(iter(feedback.aggregate(self.root)["capabilities"].values()))
        self.assertEqual(1, item["loaded"])
        self.assertEqual(0, item["executed"])

    def test_unknown_usage_reference_and_sensitive_key_are_rejected(self):
        event = valid_event()
        event["errors"][0]["usage_ids"] = ["missing"]
        with self.assertRaisesRegex(feedback.FeedbackError, "unknown usage"):
            feedback.validate_event(event)
        event = valid_event()
        event["token"] = "forbidden"
        with self.assertRaisesRegex(feedback.FeedbackError, "forbidden"):
            feedback.validate_event(event)

    def test_schema_extras_timezone_and_duplicate_logical_use_are_rejected(self):
        event = valid_event()
        event["unexpected"] = True
        with self.assertRaisesRegex(feedback.FeedbackError, "unexpected fields"):
            feedback.validate_event(event)

    def test_boolean_rating_and_broken_block_are_rejected(self):
        event = valid_event()
        event["human_feedback"] = {"status": "received", "scope": "run", "rating_1_5": True}
        with self.assertRaisesRegex(feedback.FeedbackError, "rating"):
            feedback.validate_event(event)
        path = feedback.record_event(self.root, valid_event())
        path.write_text(path.read_text(encoding="utf-8").replace("\n```\n", "\n"), encoding="utf-8")
        with self.assertRaisesRegex(feedback.FeedbackError, "malformed"):
            list(feedback.embedded_events(self.root))

    def test_cumulative_checkpoints_do_not_multiply_calls_or_errors(self):
        first = checkpoint_event()
        second = copy.deepcopy(first)
        second["event_id"] = "AF-test-run-0002"
        second["checkpoint"]["sequence"] = 2
        second["usages"][0].update(call_count=3, retry_count=2)
        for event in (first, second):
            feedback.record_event(self.root, event)
        result = feedback.aggregate(self.root)
        item = next(iter(result["capabilities"].values()))
        self.assertEqual((2, 1, 1), (result["event_count"], result["run_count"], item["executed"]))
        self.assertEqual((3, 2, 1), (item["call_count"], item["retry_count"], item["errors"]["validation"]))

    def test_duplicate_sequence_and_decreasing_counters_are_rejected_before_write(self):
        first = checkpoint_event()
        path = feedback.record_event(self.root, first)
        before = path.read_bytes()
        second = copy.deepcopy(first)
        second["event_id"] = "AF-test-run-0002"
        with self.assertRaisesRegex(feedback.FeedbackError, "sequence"):
            feedback.record_event(self.root, second)
        second["checkpoint"]["sequence"] = 2
        second["usages"][0]["call_count"] = 0
        second["usages"][0]["stages"] = ["loaded"]
        with self.assertRaises(feedback.FeedbackError):
            feedback.record_event(self.root, second)
        self.assertEqual(before, path.read_bytes())

    def test_credit_goes_to_detector_and_repair_without_blaming_them(self):
        event = checkpoint_event()
        primary = event["usages"][0]
        repair = {**primary, "usage_id": "repair", "id": "repair", "role": "supplemental"}
        event["usages"].append(repair)
        event["errors"][0].update(detected_by_usage_id="repair", recovered_by_usage_id="repair")
        result = feedback.aggregate_events([event])
        item = next(item for key, item in result["capabilities"].items() if ":repair@" in key)
        self.assertEqual((1, 1, {}), (item["detected_errors"], item["recovery_credit"], item["errors"]))
        event["errors"][0]["usage_ids"] = []
        self.assertEqual(1, len(feedback.aggregate_events([event])["unattributed_errors"]))

    def test_pages_artifacts_do_not_hide_unresolved_metadata(self):
        event = checkpoint_event()
        event["observations"] = [{"observation_id": "pending-metadata", "summary": "Process returned OK, artifacts exist, end metadata is absent.", "state": "confirmed", "requires_follow_up": True, "evidence_refs": ["evidence.txt"]}]
        with self.assertRaisesRegex(feedback.FeedbackError, "material observations"):
            feedback.validate_event(event)
        event["completion"].update(outcome="partial", validation_state="PARTIAL")
        event["errors"].append({"error_id": "reverted-edit", "category": "executor_misuse", "status": "recovered", "summary": "Incorrect edit reverted before completion.", "usage_ids": [], "evidence_refs": ["evidence.txt"], "cause_status": "confirmed", "cause_summary": "Executor changed the input before checking the authoritative rule."})
        event["errors"].append({"error_id": "missing-app-id", "category": "host_environment", "status": "recovered", "summary": "First create-version attempt stopped because application ID was missing; user supplied it.", "usage_ids": [], "evidence_refs": ["evidence.txt"], "cause_status": "confirmed", "cause_summary": "Required application identity was absent from the effective configuration."})
        feedback.record_event(self.root, event)
        receipt = feedback.check_completion(self.root, event["run_id"], event,
            expected_errors=["reverted-edit"], expected_observations=["pending-metadata"])
        self.assertEqual(event["event_id"], receipt["event_id"])

    def test_completion_detects_missing_event_evidence_and_known_error(self):
        with self.assertRaisesRegex(feedback.FeedbackError, "MISSING_EVENT"):
            feedback.check_completion(self.root, "missing")
        event = checkpoint_event()
        feedback.record_event(self.root, event)
        with self.assertRaisesRegex(feedback.FeedbackError, "expected errors"):
            feedback.check_completion(self.root, event["run_id"], expected_errors=["omitted"])
        draft = copy.deepcopy(event)
        draft["task"]["summary"] += " changed"
        with self.assertRaisesRegex(feedback.FeedbackError, "differs"):
            feedback.check_completion(self.root, event["run_id"], draft)
        (self.root / "evidence.txt").unlink()
        with self.assertRaisesRegex(feedback.FeedbackError, "missing local evidence"):
            feedback.check_completion(self.root, event["run_id"])

    def test_collect_is_idempotent_and_conflict_rolls_back_batch(self):
        event = checkpoint_event()
        feedback.record_event(self.root, event)
        store = self.root / "private/feedback.sqlite"
        self.assertEqual(1, feedback.collect([self.root], store)["inserted"])
        self.assertEqual(0, feedback.collect([self.root], store)["inserted"])
        other = self.root / "second"
        (other / ".logs").mkdir(parents=True)
        (other / ".logs/README.md").write_text("# Logs", encoding="utf-8")
        added = copy.deepcopy(event)
        added.update(project_ref="project:second", event_id="AF-second-run-01")
        feedback.record_event(other, added)
        # A later invalid source must roll back the earlier valid insertion too.
        path = feedback.log_files(self.root)[0]
        path.write_text(path.read_text(encoding="utf-8").replace("Test feedback recorder", "Different payload"), encoding="utf-8")
        with self.assertRaisesRegex(feedback.FeedbackError, "conflicting stored event"):
            feedback.collect([other, self.root], store)
        self.assertEqual(1, len(feedback.stored_events(store)))

    def test_multiple_projects_same_run_id_are_independent(self):
        first = checkpoint_event()
        second = copy.deepcopy(first)
        second["project_ref"] = "project:other"
        second["usages"][0]["outcome"] = "failed"
        second["human_feedback"] = {"status": "received", "scope": "run", "rating_1_5": 2}
        result = feedback.aggregate_events([first, second])
        item = next(iter(result["capabilities"].values()))
        self.assertEqual((2, 2, 2, 0.5), (result["project_count"], result["run_count"], item["executed"], item["success_rate"]))
        self.assertEqual(0, item["usage_ratings"]["count"])
        self.assertEqual(1, result["run_ratings"]["count"])

    def test_legacy_repeat_is_flagged_and_loaded_has_no_success_rate(self):
        first = valid_event()
        second = copy.deepcopy(first)
        second["event_id"] = "AF-test-run-0002"
        second["usages"][0]["call_count"] = 2
        result = feedback.aggregate_events([first, second])
        item = next(iter(result["capabilities"].values()))
        self.assertEqual((1, 2), (item["executed"], item["call_count"]))
        self.assertIn("lower bounds", result["warnings"][0])
        first["usages"][0]["stages"] = ["loaded"]
        first["errors"] = []
        self.assertIsNone(next(iter(feedback.aggregate_events([first])["capabilities"].values()))["success_rate"])

    def test_report_keeps_legacy_checkpoints_raw_and_context_filter_uses_latest(self):
        first = valid_event()
        second = copy.deepcopy(first)
        second["event_id"] = "AF-test-legacy-second"
        second["usages"][0]["usage_id"] = "renamed-usage"
        second["errors"] = []
        for event in (first, second):
            feedback.record_event(self.root, event)
        store = self.root / "legacy.sqlite"
        feedback.collect([self.root], store)
        result = subprocess.run([sys.executable, "-B", str(TOOL), "report", "--store", str(store)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(0, result.returncode, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual((2, 1), (report["event_count"], report["run_count"]))
        self.assertTrue(report["warnings"])

    def test_run_rating_is_not_a_skill_rating_and_cross_drive_refs_can_be_recorded(self):
        event = checkpoint_event()
        event["human_feedback"] = {"status": "received", "scope": "run", "rating_1_5": 4}
        event["usages"][0]["stages"].append("rated")
        with self.assertRaisesRegex(feedback.FeedbackError, "usage-scoped"):
            feedback.validate_event(event)
        event["usages"][0]["stages"].remove("rated")
        with patch.object(feedback.os.path, "relpath", side_effect=ValueError("different drives")):
            path = feedback.record_event(self.root, event)
        self.assertIn((self.root / "evidence.txt").as_posix(), path.read_text(encoding="utf-8"))

    def test_source_project_identity_collision_is_rejected(self):
        first = checkpoint_event()
        feedback.record_event(self.root, first)
        other = self.root / "second"
        (other / ".logs").mkdir(parents=True)
        (other / ".logs/README.md").write_text("# Logs", encoding="utf-8")
        second = copy.deepcopy(first)
        second.update(event_id="AF-other-event-01", run_id="other-run")
        feedback.record_event(other, second)
        with self.assertRaisesRegex(feedback.FeedbackError, "project_ref collision"):
            feedback.collect([self.root, other], self.root / "private.sqlite")

    def test_each_layer_can_record_skill_and_tool_and_cli_receipt(self):
        for layer, product in (("A", "xds-authoring"), ("B", "intranet-authoring"), ("C", "comex-authoring"), ("D", "authoring-tools"), ("E", "server-solving")):
            with self.subTest(layer=layer):
                event = checkpoint_event()
                event.update(event_id=f"AF-layer-{layer}-synthetic", run_id=f"layer-{layer}")
                skill = event["usages"][0]
                skill.update(product=product, group_id=f"{layer}.5")
                tool = {**skill, "usage_id": "tool", "id": "synthetic-validator", "kind": "tool", "role": "validator"}
                event["usages"].append(tool)
                event["errors"][0].update(detected_by_usage_id="tool", recovered_by_usage_id=None)
                feedback.record_event(self.root, event)
                draft = self.root / f"event-{layer}.json"
                draft.write_text(json.dumps(event), encoding="utf-8")
                result = subprocess.run([sys.executable, "-B", str(TOOL), "check-completion", str(self.root), "--run-id", event["run_id"], "--event", str(draft)], capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual(event["event_id"], json.loads(result.stdout)["event_id"])
        store = self.root / "private.sqlite"
        result = subprocess.run([sys.executable, "-B", str(TOOL), "collect", str(self.root), "--store", str(store)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(5, json.loads(result.stdout)["inserted"])
        result = subprocess.run([sys.executable, "-B", str(TOOL), "report", "--store", str(store), "--environment", "DEV"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(0, result.returncode, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual((5, 10), (report["run_count"], len(report["capabilities"])))

    def test_timezone_and_duplicate_logical_identity(self):
        event = valid_event()
        event["recorded_at"] = "2026-11-09T08:00:00"
        with self.assertRaisesRegex(feedback.FeedbackError, "timezone"):
            feedback.validate_event(event)
        event = valid_event()
        duplicate = dict(event["usages"][0])
        duplicate["usage_id"] = "usage-skill-duplicate"
        event["usages"].append(duplicate)
        with self.assertRaisesRegex(feedback.FeedbackError, "logical run/version/role"):
            feedback.validate_event(event)


if __name__ == "__main__":
    unittest.main()

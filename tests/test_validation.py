import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
APP_PATH = ROOT / "validation-server" / "app.py"
SPEC = importlib.util.spec_from_file_location("vulnforge_validation_app", APP_PATH)
validation = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validation
SPEC.loader.exec_module(validation)


class ValidationApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.flags_path = Path(self.temp_dir.name) / "flags.json"
        self.flag = "VF{unit_test_flag}"
        self.flag_hash = hashlib.sha256(self.flag.encode("utf-8")).hexdigest()
        self.flags_path.write_text(
            json.dumps({"box-01": [self.flag_hash, "a" * 64]}),
            encoding="utf-8",
        )
        self.flags_patch = patch.object(validation, "FLAGS_FILE", self.flags_path)
        self.flags_patch.start()

    def tearDown(self):
        self.flags_patch.stop()
        self.temp_dir.cleanup()

    def test_valid_flag_returns_index_without_hash(self):
        response = validation.check_flag(
            validation.FlagSubmission(box_id="box-01", flag=self.flag)
        )
        self.assertEqual(response, {"valid": True, "flag_index": 0, "total": 2})
        self.assertNotIn("flag_hash", response)

    def test_invalid_flag_is_rejected(self):
        response = validation.check_flag(
            validation.FlagSubmission(box_id="box-01", flag="VF{wrong}")
        )
        self.assertFalse(response["valid"])

    def test_unknown_target_is_rejected(self):
        response = validation.check_flag(
            validation.FlagSubmission(box_id="box-99", flag=self.flag)
        )
        self.assertFalse(response["valid"])
        self.assertEqual(response["total"], 0)

    def test_health_checks_flags_configuration(self):
        self.assertEqual(validation.health()["status"], "ok")

    def test_rate_limit_blocks_excessive_attempts(self):
        validation._attempts.clear()
        request = type("Req", (), {"client": type("C", (), {"host": "10.0.0.1"})()})()
        for _ in range(validation.RATE_LIMIT_MAX_ATTEMPTS):
            validation._rate_limit(request)
        with self.assertRaises(validation.HTTPException) as ctx:
            validation._rate_limit(request)
        self.assertEqual(ctx.exception.status_code, 429)
        validation._attempts.clear()

    def test_flags_cache_refreshes_when_file_changes(self):
        first = validation.get_hashed_flags()
        self.assertIn("box-01", first)
        self.flags_path.write_text(
            json.dumps({"box-01": ["b" * 64]}), encoding="utf-8"
        )
        second = validation.get_hashed_flags()
        self.assertEqual(second["box-01"], ["b" * 64])

    def test_malformed_hash_configuration_fails_closed(self):
        self.flags_path.write_text(
            json.dumps({"box-01": ["not-a-sha256-hash"]}),
            encoding="utf-8",
        )
        with self.assertRaises(validation.HTTPException):
            validation.get_hashed_flags()


if __name__ == "__main__":
    unittest.main()

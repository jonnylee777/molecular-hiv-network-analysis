"""Compatibility workarounds must restore the notebook process after errors."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from project_utils import legacy_gspan_pandas, require_files, trusted_ogb_loading


class ProjectUtilityTests(unittest.TestCase):
    def test_loading_restores_environment_after_failure(self):
        key = "TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"
        with patch.dict(os.environ, {key: "0"}):
            with self.assertRaises(RuntimeError):
                with trusted_ogb_loading():
                    self.assertEqual(os.environ[key], "1")
                    raise RuntimeError("simulated dataset loading failure")
            self.assertEqual(os.environ[key], "0")

    def test_loading_removes_only_its_own_environment_setting(self):
        key = "TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"
        with patch.dict(os.environ):
            os.environ.pop(key, None)
            with trusted_ogb_loading():
                self.assertEqual(os.environ[key], "1")
            self.assertNotIn(key, os.environ)

    def test_pandas_adapter_restores_state_on_error(self):
        previous = getattr(pd.DataFrame, "append", None)
        with self.assertRaises(RuntimeError):
            with legacy_gspan_pandas():
                result = pd.DataFrame({"value": [1]}).append(
                    pd.DataFrame({"value": [2]}), ignore_index=True
                )
                self.assertEqual(result["value"].tolist(), [1, 2])
                raise RuntimeError("simulated mining failure")
        self.assertIs(getattr(pd.DataFrame, "append", None), previous)

    def test_missing_input_error_identifies_file(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(FileNotFoundError, "missing.csv"):
                require_files(Path(directory) / "missing.csv")


if __name__ == "__main__":
    unittest.main()

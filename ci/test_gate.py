"""Local synthetic verification of fail-closed CI gates; no hosted calls."""
import contextlib
import io
import os
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import run_ci
import windows_list_only

REV="a"*40
HOST={"GITHUB_ACTIONS":"true","RUNNER_ENVIRONMENT":"github-hosted",
      "GITHUB_REPOSITORY":"barancennet-wq/Admin-Toolkit",
      "GITHUB_REPOSITORY_ID":"1518560395","GITHUB_REF":"refs/heads/main",
      "GITHUB_SHA":REV}

class GateTests(unittest.TestCase):
    def test_missing_pwsh_denied(self):
        with patch.object(run_ci.shutil,"which",return_value=None):
            with self.assertRaisesRegex(run_ci.GateFailure,"PowerShell 7 missing"):
                run_ci.run()
    def test_hosted_scope_or_revision_mismatch_denied(self):
        result=SimpleNamespace(stdout=REV+"\n")
        with patch.object(run_ci.subprocess,"run",return_value=result):
            with patch.dict(os.environ,HOST,clear=True):
                self.assertEqual(run_ci.verified_revision(),REV)
            for key,val in [("RUNNER_ENVIRONMENT","self-hosted"),("GITHUB_REPOSITORY","different/repo"),
                            ("GITHUB_REPOSITORY_ID","0"),("GITHUB_REF","refs/heads/other"),
                            ("GITHUB_SHA","b"*40)]:
                with self.subTest(key=key),patch.dict(os.environ,{**HOST,key:val},clear=True):
                    with self.assertRaises(run_ci.GateFailure):
                        run_ci.verified_revision()
    def test_skipped_or_incomplete_suite_denied(self):
        suite=SimpleNamespace(countTestCases=lambda:12)
        for skipped,run_count,success in [([("synthetic","not run")],12,True),([],11,True),([],12,False)]:
            result=SimpleNamespace(wasSuccessful=lambda:success,testsRun=run_count,skipped=skipped)
            with patch.object(run_ci.shutil,"which",return_value="fixture-pwsh"), \
                 patch.object(run_ci.subprocess,"run",return_value=SimpleNamespace(stdout="7.4.22\n",stderr="")), \
                 patch.object(run_ci,"verified_revision",return_value=REV), \
                 patch.object(run_ci.unittest.defaultTestLoader,"discover",return_value=suite), \
                 patch.object(run_ci.unittest,"TextTestRunner",return_value=SimpleNamespace(run=lambda _:result)), \
                 contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(run_ci.GateFailure,"did not fully pass"):
                    run_ci.run()
    def test_windows_proof_denies_unhosted_without_allocating(self):
        with patch.object(windows_list_only.platform,"system",return_value="Windows"), \
             patch.dict(os.environ,{},clear=True),patch.object(windows_list_only.tempfile,"mkdtemp") as temp:
            with self.assertRaises(RuntimeError):
                windows_list_only.run()
            temp.assert_not_called()
    def test_windows_proof_denies_nonwindows_without_allocating(self):
        with patch.object(windows_list_only.platform,"system",return_value="Linux"), \
             patch.object(windows_list_only.tempfile,"mkdtemp") as temp:
            with self.assertRaises(RuntimeError):
                windows_list_only.run()
            temp.assert_not_called()

if __name__=="__main__":
    unittest.main(verbosity=2)

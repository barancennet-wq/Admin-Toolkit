"""Strict local/hosted test entry point. No installs, external APIs or secrets."""
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
EXPECTED_TESTS=12

class GateFailure(RuntimeError):
    """Controlled, non-sensitive failure message."""

def verified_revision():
    result=subprocess.run(["git","rev-parse","HEAD"],cwd=ROOT,text=True,
                          capture_output=True,timeout=10,check=True)
    revision=result.stdout.strip()
    if not re.fullmatch(r"[a-f0-9]{40}",revision):
        raise GateFailure("Unexpected revision")
    if os.environ.get("GITHUB_ACTIONS")=="true":
        if (os.environ.get("RUNNER_ENVIRONMENT")!="github-hosted" or
            os.environ.get("GITHUB_REPOSITORY","").casefold()!="barancennet-wq/admin-toolkit" or
            os.environ.get("GITHUB_REPOSITORY_ID")!="1518560395" or
            os.environ.get("GITHUB_REF")!="refs/heads/main"):
            raise GateFailure("Hosted execution scope mismatch")
        expected=os.environ.get("GITHUB_SHA","")
        if revision!=expected or not re.fullmatch(r"[a-f0-9]{40}",expected):
            raise GateFailure("Checkout revision does not match hosted event")
    return revision

def run():
    pwsh=shutil.which("pwsh")
    if not pwsh:
        raise GateFailure("Native PowerShell 7 missing: no test skip allowed")
    version=subprocess.run([pwsh,"-NoLogo","-NoProfile","-NonInteractive",
                            "-Command","$PSVersionTable.PSVersion.ToString()"],
                           cwd=ROOT,text=True,capture_output=True,timeout=20,check=True)
    ps_version=version.stdout.strip()
    if version.stderr or not re.fullmatch(r"7\.\d+\.\d+(?:\.\d+)?",ps_version):
        raise GateFailure("Expected stable PowerShell 7 runtime")
    print("Source revision:",verified_revision(),flush=True)
    print("Runtime:",platform.system(),platform.machine(),
          "Python",platform.python_version(),"PowerShell",ps_version,flush=True)
    suite=unittest.defaultTestLoader.discover(str(ROOT/"tests"),pattern="test_*.py")
    if suite.countTestCases()!=EXPECTED_TESTS:
        raise GateFailure("Unexpected test discovery count")
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun!=EXPECTED_TESTS or result.skipped:
        raise GateFailure("Required native test suite did not fully pass (including skipped tests)")
    print("REQUIRED_NATIVE_TESTS_PASS",result.testsRun,flush=True)
    if platform.system()=="Windows":
        from windows_list_only import run as windows_run
        try:
            windows_run()
        except Exception:
            raise GateFailure("Windows list-only fixture proof failed") from None
    else:
        print("WINDOWS_LIST_ONLY_NOT_APPLICABLE: no Windows claim",flush=True)
    print("CI_ENTRYPOINT_PASS",flush=True)

if __name__=="__main__":
    try:
        # Keep import path explicit even when runner uses Python isolated mode.
        sys.path.insert(0,str(ROOT/"ci"))
        run()
    except GateFailure as exc:
        print("CI_ENTRYPOINT_FAILED:",str(exc),file=sys.stderr)
        sys.exit(1)
    except Exception:
        # Avoid dumping arbitrary environment or exception contents.
        print("CI_ENTRYPOINT_FAILED; see bounded test output above",file=sys.stderr)
        sys.exit(1)

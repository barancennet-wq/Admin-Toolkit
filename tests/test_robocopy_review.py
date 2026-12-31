"""Native PowerShell CLI integration tests; fictional arguments only."""
import concurrent.futures
import json
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]
PW=shutil.which("pwsh")
SCRIPT=ROOT/"New-RobocopyReview.ps1"
SOURCE=r"C:\LAB-FictionalAlpha"
DEST=r"D:\LAB-FictionalBeta"
OPTIONS=["/L","/COPY:DAT","/DCOPY:DA","/XJ","/SL","/R:0","/W:0","/NP"]
INVALID=[
    [], ["preview"], ["interpret"], ["unknown","0"], ["Interpret","0"],
    ["interpret","0","extra"], *[["interpret",x] for x in
       ["-1","+1","01"," 1","1 ","1.5","9e1","١","2147483648","99999999999","x"]],
    ["preview",SOURCE,DEST,"TREE"], ["preview",SOURCE,DEST,"tree","/MIR"],
    ["preview",SOURCE,SOURCE,"tree"],
    ["preview",SOURCE,SOURCE.lower().replace("lab-","LAB-"),"tree"],
    ["preview",SOURCE,SOURCE+r"\child","tree"],
    ["preview",SOURCE+r"\child",SOURCE,"tree"],
    *[["preview",x,DEST,"tree"] for x in
      [r"\\server\share",r"\\?\C:\LAB-Alpha",r"\\.\C:",r"C:\LAB-A\..\B",
       r"C:\LAB-A\.\B",r"C:\LAB-A\CON",r"C:\LAB-A\NUL",r"C:\LAB-A\COM1",
       r"C:\LAB-A\lpt9",r"C:\LAB-A\B:stream",r"C:\LAB-A\B.",r"C:\LAB-A\B ",
       r"C:\LAB-A\B*","C:/LAB-A",r"C:\LAB-A\A&whoami",r"C:\LAB-A\A|B",
       r"C:\LAB-A\A;B",r"C:\LAB-A\A%X%",r"C:\LAB-A\A~1",r"C:\LAB-A\\B",
       "C:\\LAB-A\\ä",r"C:\LAB-A\B"+chr(10),r"C:\LAB-A"+chr(92)+"A"*33,
       r"C:\WORK-RealName", "C:\\", r"C:LAB-A", "C:\\LAB-A\\", r"C:\LAB-A\A\B\C\D\E\F\G"]],
    ["preview",SOURCE,r"D:\LAB-B\NUL","tree"],
]

def run_cli(args):
    p=subprocess.run([PW,"-NoLogo","-NoProfile","-NonInteractive","-File",str(SCRIPT),*args],
                     cwd=ROOT, timeout=20, capture_output=True,text=True)
    if p.stderr or len(p.stdout.splitlines()) != 1:
        raise AssertionError("Unexpected CLI output/error")
    return p.returncode,json.loads(p.stdout),p.stdout

@unittest.skipUnless(PW,"Native pwsh unavailable")
class RobocopyCli(unittest.TestCase):
    def test_preview_fixture_manifest(self):
        manifest=json.loads((ROOT/"examples/robocopy-fictional.json").read_text())
        for item in manifest["plans"]:
            ret, report, raw=run_cli(["preview",item["source"],item["destination"],item["scope"]])
            self.assertEqual(ret,0)
            self.assertEqual(report["status"],"fictional-plan-only")
            self.assertEqual(report["options"],OPTIONS+(["/E"] if item["scope"]=="tree" else []))
            self.assertEqual(len(report["checks"]),6)
            self.assertFalse(any(report[k] for k in ("executed","paths_resolved","verified")))
            self.assertNotIn("Documents",raw)
    def test_exit_code_flags(self):
        codes=list(range(17))+[32,256,2147483647]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results=list(pool.map(run_cli, [["interpret",str(c)] for c in codes]))
        for c,(ret,r,_) in zip(codes,results):
            with self.subTest(code=c):
                self.assertEqual(r["code"],c)
                self.assertFalse(r["verified"])
                if c>=8:
                    self.assertEqual((ret,r["status"]),(1,"copy-failure"))
                    self.assertTrue(all(r[k] is None for k in ("copied_flag","extra_flag","mismatch_flag")))
                else:
                    self.assertEqual(ret,0)
                    self.assertEqual([r[k] for k in ("copied_flag","extra_flag","mismatch_flag")],
                                     [bool(c&1),bool(c&2),bool(c&4)])
                    self.assertEqual(r["status"],"nonfatal-review-required" if c&6 else "nonfatal-copy-flag" if c&1 else "nonfatal-no-copy-flag")
    def test_invalid_fails_closed(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results=list(pool.map(run_cli,INVALID))
        for args,(ret,report,raw) in zip(INVALID,results):
            with self.subTest(args=args):
                self.assertEqual((ret,report),(2,{"schema":1,"mode":"invalid","status":"invalid-input","verified":False}))
                self.assertNotIn("Fictional",raw)
    def test_privacy_and_determinism(self):
        a=run_cli(["preview",SOURCE,DEST,"tree"])
        b=run_cli(["preview",SOURCE,DEST,"tree"])
        self.assertEqual(a,b)
        self.assertNotIn("Fictional",a[2])
        self.assertNotIn(str(ROOT),a[2])
    def test_native_ast_allowlist(self):
        cmd="$t=$null;$e=$null;$a=[System.Management.Automation.Language.Parser]::ParseFile($env:REVIEW_SOURCE,[ref]$t,[ref]$e); if($e.Count){exit 2}; $a.FindAll({param($n) $n -is [System.Management.Automation.Language.CommandAst]},$true)|ForEach-Object {$_.GetCommandName()}|Sort-Object -Unique"
        import os
        p=subprocess.run([PW,"-NoLogo","-NoProfile","-NonInteractive","-Command",cmd],env={**os.environ,"REVIEW_SOURCE":str(SCRIPT)},capture_output=True,text=True,timeout=20)
        self.assertEqual(p.returncode,0)
        self.assertEqual(p.stderr,"")
        self.assertEqual(set(p.stdout.splitlines()),{"Set-StrictMode","ConvertTo-Json","Test-LabPath","Test-Overlap","Write-Result"})
if __name__=="__main__":unittest.main()

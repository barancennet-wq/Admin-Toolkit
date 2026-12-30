"""Standard-library tests; actual PS CLI requires an existing pwsh runtime.

The independent arithmetic oracle tests the documented contract, not the
PowerShell implementation when pwsh is missing. No system data or network.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]
PW=shutil.which("pwsh")
LIMIT=10**12
FIELDS={"schema","status","allocation_fits","absolute_reserve_met",
        "percentage_reserve_met","remaining_free_band","deficit_band"}

def reference(args):
    if len(args)!=5 or any(not isinstance(x,str) or not re.fullmatch(r"0|[1-9][0-9]{0,12}",x) for x in args):
        return 2,{"schema":1,"status":"invalid-input"}
    total,free,planned,reserve,percent=map(int,args)
    if max(total,free,planned,reserve,percent)>LIMIT or not total or free>total or reserve>total or percent>100:
        return 2,{"schema":1,"status":"invalid-input"}
    pr=(total*percent+99)//100
    fits=planned<=free
    remaining=max(0,free-planned)
    deficit=max(0,planned+max(reserve,pr)-free)
    ready=fits and deficit==0
    pct=remaining*100//total
    free_band=("0-4%" if pct<5 else "5-9%" if pct<10 else "10-19%" if pct<20 else "20-49%" if pct<50 else "50-100%") if fits else None
    deficit_band="none" if deficit==0 else "under-1-GiB" if deficit<1024 else "1-to-under-10-GiB" if deficit<10240 else "10-to-under-100-GiB" if deficit<102400 else "100-GiB-or-more"
    return (0 if ready else 1), dict(schema=1,status="policy-met" if ready else "insufficient-capacity" if not fits else "reserve-not-met",
        allocation_fits=fits,absolute_reserve_met=remaining>=reserve if fits else None,
        percentage_reserve_met=remaining>=pr if fits else None,remaining_free_band=free_band,deficit_band=deficit_band)

VALID=[
    ["10240","5120","1024","512","10"],
    ["10240","1024","512","0","10"],
    ["10240","512","1024","256","10"],
    ["1","0","0","0","0"],
    ["1","1","0","0","1"],
    ["1","0","0","0","1"],
    ["101","10","0","0","10"], # ceil(10.1)=11
    ["101","11","0","0","10"],
    ["100","10","0","11","5"], # absolute reserve dominates
    ["100","10","0","5","11"], # percentage reserve dominates
    ["100","10","10","0","0"],
    ["100","100","0","100","100"],
    ["1000000000000","1000000000000","1000000000000","1000000000000","100"],
    ["1000000000000","1000000000000","0","0","100"],
    ["100","100","101","0","0"],
]
VALID += [["100",str(x),"0","0","0"] for x in (4,5,9,10,19,20,49,50)]
VALID += [["1000000","0",str(x),"0","0"] for x in (1,1023,1024,10239,10240,102399,102400)]
INVALID=[
    [],["1"],["1","0","0","0","0","0"],
    ["0","0","0","0","0"],["1","2","0","0","0"],["1","1","0","2","0"],
    ["1","1","0","0","101"],["1000000000001","0","0","0","0"],
    ["1","0","0","0","1000000000000000000000"],
]
INVALID += [[x,"0","0","0","0"] for x in ("-1","+1","01"," 1","1 ","1.5","1e3","١","1\n","1\r","NaN","Infinity","PRIVATE-SENTINEL")]

class ContractTests(unittest.TestCase):
    def test_examples(self):
        for ex in json.loads((ROOT/"examples/fictional-cases.json").read_text()):
            with self.subTest(case=ex["description"]):
                code,report=reference(ex["args"]);self.assertEqual(code,ex["exit"]);self.assertEqual(report["status"],ex["status"])
    def test_boundary_and_ceil(self):
        self.assertEqual(reference(["101","10","0","0","10"])[1]["percentage_reserve_met"],False)
        self.assertEqual(reference(["101","11","0","0","10"])[0],0)
        self.assertEqual(reference(["1","0","0","0","0"])[0],0)
        self.assertEqual(reference(["1","0","0","0","1"])[0],1)
        self.assertEqual(reference(["100","10","11","0","0"])[1]["remaining_free_band"],None)
    def test_exhaustive_small_contract(self):
        for total in range(1,21):
            for free in range(total+1):
                for planned in range(total+2):
                    for reserve in (0,total//2,total):
                        for percent in (0,1,25,99,100):
                            code,r=reference(list(map(str,(total,free,planned,reserve,percent))))
                            expected=planned<=free and free-planned>=reserve and (free-planned)*100>=total*percent
                            self.assertEqual(code==0,expected)
                            self.assertEqual(set(r),FIELDS)
    def test_invalid_contract(self):
        for args in INVALID:
            with self.subTest(args=args):self.assertEqual(reference(args),(2,{"schema":1,"status":"invalid-input"}))

@unittest.skipUnless(PW,"PowerShell executable unavailable; CLI behavior NOT verified")
class ActualPowerShellTests(unittest.TestCase):
    def run_cli(self,args):
        p=subprocess.run([PW,"-NoLogo","-NoProfile","-NonInteractive","-File",str(ROOT/"Measure-StorageHeadroom.ps1"),*args],
                         cwd=ROOT,timeout=10,capture_output=True,text=True)
        self.assertEqual(p.stderr,"")
        self.assertNotIn("PRIVATE-SENTINEL",p.stdout)
        self.assertNotIn(str(ROOT),p.stdout)
        self.assertEqual(len(p.stdout.splitlines()),1)
        return p.returncode,json.loads(p.stdout)
    def test_actual_valid_cases(self):
        for args in VALID:
            with self.subTest(args=args):self.assertEqual(self.run_cli(args),reference(args))
    def test_actual_invalid_cases(self):
        for args in INVALID:
            with self.subTest(args=args):self.assertEqual(self.run_cli(args),reference(args))
    def test_actual_deterministic_and_redacted(self):
        args=["131071","93721","12347","8191","19"]
        a=self.run_cli(args);b=self.run_cli(args)
        self.assertEqual(a,b);self.assertEqual(a,reference(args))
        self.assertTrue(all(x not in json.dumps(a[1]) for x in args[:4]))

if __name__=="__main__":unittest.main()

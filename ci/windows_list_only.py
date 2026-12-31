"""Windows-only proof for the tool's fixed /L option manifest.

Creates only small fictional test files in a newly allocated temporary
directory. Does not remove files (ephemeral hosted runner owns cleanup).
Never invokes a copy-capable Robocopy argument set.
"""
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import tempfile

OPTIONS=("/L","/COPY:DAT","/DCOPY:DA","/XJ","/SL","/R:0","/W:0","/NP","/E")
def snapshot(root):
    # All paths originate under this run's newly created fixture root.
    items={}
    for path in [root,*sorted(root.rglob("*"))]:
        if path.is_symlink():
            raise RuntimeError("Unexpected fixture link")
        st=path.stat()
        if path.is_dir():
            value=("dir",st.st_mtime_ns)
        elif path.is_file():
            value=("file",st.st_size,st.st_mtime_ns,hashlib.sha256(path.read_bytes()).hexdigest())
        else:
            raise RuntimeError("Unexpected nonregular fixture")
        items[str(path.relative_to(root))]=value
    return items

def run():
    if platform.system()!="Windows":
        raise RuntimeError("Windows Robocopy proof must run only on Windows")
    if (os.environ.get("GITHUB_ACTIONS")!="true" or
        os.environ.get("RUNNER_ENVIRONMENT")!="github-hosted" or
        os.environ.get("RUNNER_OS")!="Windows" or
        os.environ.get("GITHUB_REPOSITORY","").casefold()!="barancennet-wq/admin-toolkit" or
        os.environ.get("GITHUB_REPOSITORY_ID")!="1518560395" or
        os.environ.get("GITHUB_REF")!="refs/heads/main"):
        raise RuntimeError("List-only proof restricted to the designated hosted Windows job")
    sysroot=Path(os.environ.get("SystemRoot",""))
    if not sysroot.is_absolute():
        raise RuntimeError("Invalid system directory")
    executable=sysroot/"System32"/"robocopy.exe"
    if not executable.is_file():
        raise RuntimeError("Windows Robocopy unavailable")
    root=Path(tempfile.mkdtemp(prefix="LAB-Robocopy-CI-"))
    source=root/"LAB-Source";dest=root/"LAB-Dest"
    source.mkdir();dest.mkdir();(source/"empty").mkdir()
    fixture={
        source/"source-only.txt":b"fictional source only\n",
        source/"common.txt":b"fictional source version\n",
        dest/"common.txt":b"fictional destination version\n",
        dest/"destination-extra.txt":b"fictional extra destination record\n",
    }
    for i,(path,data) in enumerate(fixture.items()):
        path.write_bytes(data)
        os.utime(path,ns=(1_700_000_000_000_000_000,1_700_000_000_000_000_000+i*10_000_000_000))
    before=snapshot(root)
    # List only; exact paths are created above, no user argument or shell.
    result=subprocess.run([str(executable),str(source),str(dest),*OPTIONS],
                           cwd=root,stdin=subprocess.DEVNULL,capture_output=True,
                           timeout=30,check=False)
    after=snapshot(root)
    if not 0<=result.returncode<=7 or before!=after:
        raise RuntimeError("List-only operation not verified")
    if (dest/"source-only.txt").exists() or (dest/"empty").exists() or not (dest/"destination-extra.txt").is_file():
        raise RuntimeError("Unexpected destination change")
    # Output intentionally excludes Robocopy logs, temp path and host details.
    print("WINDOWS_LIST_ONLY_PASS", "code",result.returncode,
          "tree/content/last-write-times unchanged",flush=True)

if __name__=="__main__":
    run()

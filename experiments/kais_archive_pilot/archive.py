"""Download exact, already completed CI outputs; archive only verified ZIP bytes.
No third-party source is executed; authenticated redirect uses curl's normal
cross-host credential stripping. Do not store credentials in outputs.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
from zipfile import ZipFile

ROOT=Path("results/kais_comparative_pilot")
entries=json.loads((ROOT/"artifact_manifest.json").read_text())
dest=ROOT/"raw_archives"
dest.mkdir(exist_ok=True)
assert os.environ["GITHUB_REPOSITORY"]=="Fiutten/MouseClaimBench"
assert os.environ["GITHUB_REF"]=="refs/heads/work/kais-comparative-audit-20261206"
for e in entries:
    path=dest/e["archive"]
    subprocess.run(["curl","-fsSL","--retry","3","-H","Authorization: Bearer "+os.environ["GH_TOKEN"],
      "-H","Accept: application/vnd.github+json",
      "https://api.github.com/repos/Fiutten/MouseClaimBench/actions/artifacts/"+str(e["artifact_id"])+"/zip",
      "-o",str(path)],check=True)
    b=path.read_bytes()
    actual=hashlib.sha256(b).hexdigest()
    assert actual==e["sha256"], (path,actual,e["sha256"])
    assert len(b)==e["bytes"], (path,len(b),e["bytes"])
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(set(z.namelist()))
        assert all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in z.namelist())
        assert any(n.endswith("summary.json") for n in z.namelist())
    print("ARCHIVE_VERIFIED",path,actual,len(b),flush=True)

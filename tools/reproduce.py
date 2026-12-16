"""Repository-level diagnostic/reproduction tools. Never modifies original evidence."""
import argparse, gzip, hashlib, json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "evidence"
def digest(b): return hashlib.sha256(b).hexdigest()
def history_bytes():
    index=json.loads((E/"v0.3/history-index.json").read_text())
    chunks=[]
    for row in index["ordered_chunks"]:
        b=gzip.decompress((ROOT/row["path"]).read_bytes())
        assert digest(b)==row["uncompressed_sha256"],row["path"]
        assert len(b.splitlines())==row["histories"],row["path"]
        chunks.append(b)
    b=b"".join(chunks)
    assert digest(b)==index["original_sha256"]
    assert len(b.splitlines())==144
    return b
def verify():
    current=E/"payload-sha256-v0.4.txt"
    public_manifest=E/"payload-sha256-public-v0.2.txt"
    manifest_path=public_manifest if public_manifest.is_file() else E/"payload-sha256.txt"
    if current.is_file(): manifest_path=current
    lines=manifest_path.read_text().splitlines()
    for line in lines:
        sha,name=line.split("  ",1)
        assert digest((ROOT/name).read_bytes())==sha,name
    manifest=json.loads(gzip.decompress((E/"v0.2/frozen.json.gz").read_bytes()))
    assert digest(gzip.decompress((E/"v0.2/frozen.json.gz").read_bytes()))==json.loads((E/"archive-provenance.json").read_text())["v0.2_original_manifest_sha256"]
    n=0
    for name,sha in manifest["source_sha256"].items():
        if not name.endswith(".py"): continue # Original private planning docs not copied
        p=ROOT/"experiments/v0.2"/name
        assert digest(p.read_bytes())==sha,name
        if (ROOT/"experiments/v0.2.1"/name).exists():
            assert digest((ROOT/"experiments/v0.2.1"/name).read_bytes())==sha,name
        n+=1
    for line in (ROOT/"experiments/v0.3/freeze.sha256").read_text().splitlines():
        sha,name=line.split("  ",1)
        assert digest((ROOT/"experiments/v0.3"/name).read_bytes())==sha,name
    history_bytes()
    print(f"Verified {len(lines)} payload entries, {n} v0.2 executable source/test hashes, all v0.3 freeze checks, 144 original history records.")
def run(cmd,cwd):
    subprocess.run([sys.executable,*cmd],cwd=cwd,check=True)
def tests():
    for v in ("v0.2","v0.2.1","v0.3"):
        print("Testing",v,flush=True)
        run(["-m","unittest","-v"] if v=="v0.3" else ["-m","unittest","discover","-s","tests","-v"],ROOT/"experiments"/v)
    run(["test_supplement.py","-v"],ROOT/"experiments/v0.4")
def fulfillment(out):
    run(["fulfillment.py","--out",str(out)],ROOT/"experiments/v0.3")
    assert (out/"summary.csv").read_bytes()==(E/"v0.3/summary.csv").read_bytes(),"summary differs; preserve output"
    assert (out/"histories.jsonl").read_bytes()==history_bytes(),"histories differ; preserve output"
    print("Both regenerated files match the frozen archived bytes exactly.")
def extension_inputs(out):
    shutil.copytree(ROOT/"experiments/v0.2.1",out,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
    for name in ("baseline_frozen.json","baseline_metrics.json","extension_metrics.json","baseline_P1_P3_metrics_with_waiting.json"):
        (out/name).write_bytes(gzip.decompress((E/"v0.2.1"/(name+".gz")).read_bytes()))
    print("Staged original extension data",out)
def main():
    if not __debug__: raise RuntimeError("Use Python without -O for verification")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["verify","tests","fulfillment","supplement","extension-inputs"])
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.command in ("fulfillment","supplement","extension-inputs") and (a.out is None or a.out.exists()):p.error("fresh --out required")
    if a.command=="verify":verify()
    elif a.command=="tests":tests()
    elif a.command=="fulfillment":fulfillment(a.out.resolve())
    elif a.command=="supplement":run(["run.py","--out",str(a.out.resolve()),"--verify"],ROOT/"experiments/v0.4")
    else:extension_inputs(a.out.resolve())
if __name__=="__main__":main()

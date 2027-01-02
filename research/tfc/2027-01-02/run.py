from pathlib import Path
import hashlib,sys,subprocess
base=Path(__file__).resolve().parent
if __name__=="__main__":
    if sys.argv[1:]==["--verify"]:
        entries=(base/"SHA256SUMS.txt").read_text(encoding="utf8").splitlines()
        for row in entries:
            digest,name=row.split("  ",1)
            if hashlib.sha256((base/name).read_bytes()).hexdigest()!=digest:raise SystemExit("Modified "+name)
        print("Verified",len(entries),"files")
    elif not sys.argv[1:]:
        for p in ("run_cap","packets","zeros","mixed","fourth","audit","joint","figures"):
            print(p,flush=True)
            subprocess.run([sys.executable,"-B",str(base/(p+".py"))],cwd=base,check=True)
        print("All calculations complete")
    else:raise SystemExit("Use run.py or run.py --verify")

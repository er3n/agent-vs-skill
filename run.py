"""Run complaints through A, B and C.  python run.py A B C [--n 50]"""
import argparse
import json
import time
from pathlib import Path

from common import set_tag

ROOT = Path(__file__).parent
ap = argparse.ArgumentParser()
ap.add_argument("methods", nargs="+")
ap.add_argument("--n", type=int, default=50)
args = ap.parse_args()

complaints = json.loads((ROOT / "data" / "complaints.json").read_text(encoding="utf-8"))[: args.n]
mods = {"A": "impl_a", "B": "impl_b", "C": "impl_c"}

with open(ROOT / "logs" / "runs.jsonl", "a", encoding="utf-8") as log:
    for m in args.methods:
        impl = __import__(mods[m])
        for c in complaints:
            tag = f"{m}-{c['id']:02d}"
            set_tag(tag)
            t0 = time.perf_counter()
            try:
                out = impl.run(c["text"])
            except Exception as e:
                out = {"error": repr(e)[:300]}
            rec = {"tag": tag, "method": m, "id": c["id"], "label": c["label"],
                   "wall_ms": round((time.perf_counter() - t0) * 1000), **out}
            log.write(json.dumps(rec, ensure_ascii=False) + "\n")
            log.flush()
            print(tag, rec["wall_ms"], "ms", out.get("category", out.get("result", ""))[:60] if isinstance(out.get("category", out.get("result", "")), str) else "", flush=True)
        set_tag("idle")

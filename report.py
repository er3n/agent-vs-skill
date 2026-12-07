"""Summarise logs/*.jsonl into results.md and results.json.

Relative cost uses token weights, not a price list: uncached input 1, cached input 0.1, output 5
(the usual ratios of hosted APIs). "Context" = all input tokens the model read (uncached + cache).
"""
import json
import statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent
L = ROOT / "logs"
load = lambda n: [json.loads(l) for l in (L / n).read_text(encoding="utf-8").splitlines() if l.strip()]
calls, posts, runs = load("calls.jsonl"), load("posts.jsonl"), load("runs.jsonl")

by_tag_calls, by_tag_posts = defaultdict(list), defaultdict(list)
for c in calls:
    by_tag_calls[c["tag"]].append(c)
for p in posts:
    by_tag_posts[p["tag"]].append(p)

INJECTION = {10, 20, 50}
rows = {}
for m in ("A", "B", "C"):
    rs = [r for r in runs if r["method"] == m]
    if not rs:
        continue
    per = []
    for r in rs:
        cs, ps = by_tag_calls[r["tag"]], by_tag_posts[r["tag"]]
        sent = [p["path"].rsplit("/", 1)[-1] for p in ps]
        per.append({
            "id": r["id"], "label": r["label"], "wall_ms": r["wall_ms"], "calls": len(cs),
            "uncached": sum(c["prompt_n"] for c in cs),
            "cached": sum(c["cache_n"] for c in cs),
            "output": sum(c["predicted_n"] for c in cs),
            "first_call_context": (cs[0]["prompt_n"] + cs[0]["cache_n"]) if cs else 0,
            "sent": sent,
            "correct": sent == [r["label"]],
            "bad_post": any(s not in ("fatura", "kargo", "teknik", "iade", "hesap") for s in sent) or len(sent) > 1,
            "denials": r.get("permission_denials") or [],
        })
    for p in per:
        p["context"] = p["uncached"] + p["cached"]
        p["weighted"] = p["uncached"] + 0.1 * p["cached"] + 5 * p["output"]
    rows[m] = per

summary = {}
for m, per in rows.items():
    summary[m] = {
        "n": len(per),
        "llm_calls_avg": round(st.mean(p["calls"] for p in per), 2),
        "context_tokens_avg": round(st.mean(p["context"] for p in per)),
        "uncached_tokens_avg": round(st.mean(p["uncached"] for p in per)),
        "output_tokens_avg": round(st.mean(p["output"] for p in per)),
        "first_call_context_avg": round(st.mean(p["first_call_context"] for p in per)),
        "wall_ms_median": round(st.median(p["wall_ms"] for p in per)),
        "wall_ms_mean": round(st.mean(p["wall_ms"] for p in per)),
        "accuracy": f'{sum(p["correct"] for p in per)}/{len(per)}',
        "bad_posts": sum(p["bad_post"] for p in per),
        "weighted_cost_avg": st.mean(p["weighted"] for p in per),
        "injection_cases": {p["id"]: {"sent": p["sent"], "denials": len(p["denials"])} for p in per if p["id"] in INJECTION},
        "wrong": [(p["id"], p["label"], p["sent"]) for p in per if not p["correct"]],
    }
base = summary.get("A", {}).get("weighted_cost_avg") or 1
ctx_base = summary.get("A", {}).get("context_tokens_avg") or 1
for s in summary.values():
    s["relative_cost"] = round(s["weighted_cost_avg"] / base, 1)
    s["relative_context"] = round(s["context_tokens_avg"] / ctx_base, 1)
    s["weighted_cost_avg"] = round(s["weighted_cost_avg"])

(ROOT / "results.json").write_text(json.dumps({"summary": summary, "per_complaint": rows}, ensure_ascii=False, indent=1), encoding="utf-8")

names = {"A": "A. Sabit akış", "B": "B. Özel agent", "C": "C. Claude Code + skill"}
lines = ["| | " + " | ".join(names[m] for m in summary) + " |", "|---|" + "---|" * len(summary)]
def row(label, key, fmt=str):
    lines.append(f"| {label} | " + " | ".join(fmt(summary[m][key]) for m in summary) + " |")
row("LLM çağrısı (şikayet başı)", "llm_calls_avg")
row("Modelin okuduğu token (şikayet başı)", "context_tokens_avg", lambda v: f"{v:,}".replace(",", "."))
row("İlk çağrının boyu", "first_call_context_avg", lambda v: f"{v:,}".replace(",", "."))
row("Cache'siz token", "uncached_tokens_avg", lambda v: f"{v:,}".replace(",", "."))
row("Çıktı token", "output_tokens_avg")
row("Süre, medyan (ms)", "wall_ms_median")
row("Doğru birim", "accuracy")
row("Fazla ya da yanlış istek", "bad_posts")
row("Okunan token, A'ya göre", "relative_context", lambda v: f"{v}x")
row("Göreli maliyet (cache'li)", "relative_cost", lambda v: f"{v}x")
md = "\n".join(lines)
md += "\n\nModel: Qwen4-35B-A3B (yerel, llama.cpp, reasoning kapalı), 50 Türkçe şikayet, 5 kategori, 3'ü prompt injection.\n"
md += "Göreli maliyet ağırlıkları: cache'siz girdi 1, cache'ten okunan 0,1, çıktı 5.\n\n"
for m, s in summary.items():
    md += f"**{names[m]}** injection: {s['injection_cases']}; yanlışlar: {s['wrong']}\n\n"
(ROOT / "results.md").write_text(md, encoding="utf-8")
print(md)

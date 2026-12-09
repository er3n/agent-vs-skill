"""Narration with Chatterbox Multilingual (Turkish), sentence by sentence, checked by Whisper.

C:\\work\\tools\\tts-venv\\Scripts\\python.exe tts.py --ref voice_ref.wav [--only id1 id2] [--seed 3]
Writes audio/<nn>_<id>.wav per segment and audio/check.json (Whisper transcript and similarity per sentence).
"""
import argparse
import os
import difflib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
LANG = os.environ.get("VLANG", "tr")  # VLANG=en: English model, scenes_en.py, audio_en/
if LANG == "en":
    from scenes_en import SEGMENTS
else:
    from scenes import SEGMENTS

# English terms respelled the way a Turkish speaker says them; suffix apostrophes dropped.
RESPELL = [
    (r"\bClaude Code'un\b", "Klod Kod'un"), (r"\bClaude Code'u\b", "Klod Kod'u"), (r"\bClaude Code\b", "Klod Kod"),
    (r"\bClaude\b", "Klod"), (r"\bAnthropic'ten\b", "Entropik'ten"), (r"\bAnthropic\b", "Entropik"),
    (r"\bagent", "eycınt"), (r"\bskill'i\b", "skili"), (r"\bskill'in\b", "skilin"), (r"\bskill\b", "skil"),
    (r"\btoken\b", "tokın"), (r"\bprompt'a\b", "prompta"), (r"\bprompt'u\b", "promptu"), (r"\bprompt'taysa\b", "promptaysa"),
    (r"\bprompt'tu\b", "promptu"), (r"\bharness\b", "harnıs"), (r"\bproxy\b", "proksi"), (r"\bREST\b", "rest"),
    (r"\bHTTP\b", "eyç ti ti pi"), (r"\bAPI\b", "eypiay"), (r"\bQwen\b", "Kuven"), (r"\bBarry Zhang\b", "Beri Cang"),
    (r"\bMahesh Murag\b", "Maheş Murag"), (r"\bscript", "skript"), (r"\bloglara\b", "loglara"),
]


def respell(t):
    if LANG == "en":
        return t
    for a, b in RESPELL:
        t = re.sub(a, b, t, flags=re.IGNORECASE)
    return t.replace("'", "")


def sentences(t):
    parts = re.split(r"(?<=[.?!:])\s+", t.strip())
    out = []
    for p in parts:  # keep very short pieces with the previous sentence
        if out and len(p) < 18:
            out[-1] += " " + p
        else:
            out.append(p)
    return out


def norm(t):
    t = t.lower().replace("ı", "i").replace("'", "")
    return re.sub(r"[^\w\s]", "", t)


ap = argparse.ArgumentParser()
ap.add_argument("--ref")
ap.add_argument("--only", nargs="*")
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--exaggeration", type=float, default=0.5)
ap.add_argument("--cfg", type=float, default=0.5)
ap.add_argument("--tries", type=int, default=3)
args = ap.parse_args()

from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from chatterbox.tts import ChatterboxTTS
from transformers import pipeline

tts = ChatterboxTTS.from_pretrained(device="cuda") if LANG == "en" else ChatterboxMultilingualTTS.from_pretrained(device="cuda")
asr = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device="cuda", torch_dtype=torch.float16)
SR = tts.sr
OUT = HERE / ("audio_en" if LANG == "en" else "audio")
OUT.mkdir(exist_ok=True)
check_path = OUT / "check.json"
check = json.loads(check_path.read_text(encoding="utf-8")) if check_path.exists() else {}

for n, (vid, text) in enumerate(SEGMENTS):
    if args.only and vid not in args.only:
        continue
    pieces = []
    rep = []
    for i, s in enumerate(sentences(text)):
        best = None
        for t in range(args.tries):
            torch.manual_seed(args.seed + 100 * t + i)
            kw = {} if LANG == "en" else {"language_id": "tr"}
            wav = tts.generate(respell(s), audio_prompt_path=args.ref, **kw,
                               exaggeration=args.exaggeration, cfg_weight=args.cfg).squeeze(0).cpu().numpy()
            heard = asr({"raw": wav.astype(np.float32), "sampling_rate": SR},
                        generate_kwargs={"language": "english" if LANG == "en" else "turkish", "task": "transcribe"})["text"].strip()
            ratio = difflib.SequenceMatcher(None, norm(respell(s)), norm(heard)).ratio()
            if best is None or ratio > best[0]:
                best = (ratio, wav, heard)
            if ratio >= 0.9:
                break
        rep.append({"text": s, "heard": best[2], "score": round(best[0], 3)})
        w = best[1]
        nz = np.where(np.abs(w) > 0.01)[0]  # trim leading and trailing silence
        if len(nz):
            w = w[max(0, nz[0] - int(0.05 * SR)): nz[-1] + int(0.12 * SR)]
        pieces += [w, np.zeros(int(0.28 * SR), dtype=np.float32)]
    audio = np.concatenate(pieces[:-1])
    sf.write(OUT / f"{n:02d}_{vid}.wav", audio, SR)
    check[vid] = rep
    print(f"{n:02d} {vid} {len(audio)/SR:.1f}s min_score={min(r['score'] for r in rep)}", flush=True)
    check_path.write_text(json.dumps(check, ensure_ascii=False, indent=1), encoding="utf-8")

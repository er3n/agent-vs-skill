"""Sentence start times per segment, from the 0.28 s gaps tts.py puts between sentences.
Writes audio/cues.json: {id: {"dur": seconds, "s": [start of each sentence]}} (times relative to the wav)."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import soundfile as sf

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
LANG = os.environ.get("VLANG", "tr")
if LANG == "en":
    from scenes_en import SEGMENTS
else:
    from scenes import SEGMENTS
AUDIO = HERE / ("audio_en" if LANG == "en" else "audio")


def sentences(t):  # same split as tts.py
    parts = re.split(r"(?<=[.?!:])\s+", t.strip())
    out = []
    for p in parts:
        if out and len(p) < 18:
            out[-1] += " " + p
        else:
            out.append(p)
    return out


cues = {}
for n, (vid, text) in enumerate(SEGMENTS):
    wav = AUDIO / f"{n:02d}_{vid}.wav"
    dur = sf.info(str(wav)).duration
    sents = sentences(text)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "silencedetect=n=-40dB:d=0.22", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    gaps = [(s, e) for s, e in zip(starts, ends) if s > 0.1 and e < dur - 0.05]
    if len(gaps) >= len(sents) - 1 and len(sents) > 1:
        # expected boundary from character share; take the gap that is long and close to it, in order
        total = sum(len(s) for s in sents)
        s_times, acc, last = [0.0], 0, 0.0
        for s in sents[:-1]:
            acc += len(s)
            exp = dur * acc / total
            cands = [g for g in gaps if g[1] > last + 0.5]
            g = min(cands, key=lambda g: abs(g[1] - exp) - 3 * (g[1] - g[0])) if cands else (exp, exp)
            s_times.append(g[1])
            last = g[1]
        how = "silence"
    else:
        total = sum(len(s) for s in sents)
        s_times, t = [], 0.0
        for s in sents:
            s_times.append(round(t, 2))
            t += dur * len(s) / total
        how = "chars"
    cues[vid] = {"dur": round(dur, 3), "s": [round(x, 2) for x in s_times], "text": sents}
    print(f"{vid:16s} {dur:5.1f}s {how:7s} {[round(x,1) for x in s_times]}")
(AUDIO / "cues.json").write_text(json.dumps(cues, ensure_ascii=False, indent=1), encoding="utf-8")

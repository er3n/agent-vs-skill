"""Render the animated scenes frame by frame (headless Chrome via Playwright) into out/clips/NNN_<id>.mp4 with narration.

python render_anim.py [--only id ...] [--workers 4] [--preview id t1 t2 ...]   (preview: PNG frames at given seconds)
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
LANG = os.environ.get("VLANG", "tr")  # VLANG=en: scenes_en.py, audio_en/, anim_en.html, out_en/
if LANG == "en":
    from scenes_en import SEGMENTS
else:
    from scenes import SEGMENTS
AUDIO = HERE / ("audio_en" if LANG == "en" else "audio")
OUTD = HERE / ("out_en" if LANG == "en" else "out")
PAGE = "anim_en.html" if LANG == "en" else "anim.html"

FPS, LEAD, TAIL = 30, 0.15, 0.45
CLIPS = OUTD / "clips"
CUES = json.loads((AUDIO / "cues.json").read_text(encoding="utf-8"))
SKIP_NARRATION = {"close_repo"}


def jobs():
    out, T = [], 7.0  # global time offset keeps the background moving continuously
    for n, (vid, _) in enumerate(SEGMENTS):
        if vid in SKIP_NARRATION:
            continue
        c = CUES[vid]
        d = LEAD + c["dur"] + TAIL
        out.append({"vid": vid, "n": n, "d": d, "T": T, "cues": [round(x + LEAD, 2) for x in c["s"]],
                    "wav": str(AUDIO / f"{n:02d}_{vid}.wav"), "dst": str(CLIPS / f"{n + 1:03d}_{vid}.mp4")})
        T += d
    out.append({"vid": "close_repo", "n": 999, "d": 5.0, "T": T + 8, "cues": [0], "wav": None,
                "dst": str(CLIPS / "999_endcard.mp4")})
    return out


def url(j, t=0):
    return (HERE / PAGE).as_uri() + f"?id={j['vid']}&s={','.join(map(str, j['cues']))}&T={j['T']:.2f}&t={t}"


def render(j):
    from playwright.sync_api import sync_playwright
    frames = round(j["d"] * FPS)
    enc = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-"]
    if j["wav"]:
        ms = int(LEAD * 1000)
        enc += ["-i", j["wav"], "-af", f"adelay={ms}|{ms},apad,atrim=0:{j['d']:.3f},aformat=sample_rates=48000:channel_layouts=stereo"]
    else:
        enc += ["-f", "lavfi", "-t", f"{j['d']:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    enc += ["-map", "0:v", "-map", "1:a", "-t", f"{j['d']:.3f}", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "18",
            "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", j["dst"]]
    ff = subprocess.Popen(enc, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--force-device-scale-factor=1"])
        page = b.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(url(j))
        page.wait_for_function("window.READY === true")
        page.wait_for_timeout(300)  # fonts
        for i in range(frames):
            page.evaluate(f"setTime({i / FPS:.4f})")
            ff.stdin.write(page.screenshot(type="jpeg", quality=92))
        b.close()
    ff.stdin.close()
    ff.wait()
    return f"{j['vid']} {j['d']:.1f}s {frames} frames"


def preview(vid, times):
    from playwright.sync_api import sync_playwright
    j = next(x for x in jobs() if x["vid"] == vid)
    out = OUTD / "preview"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        page = b.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(url(j))
        page.wait_for_function("window.READY === true")
        page.wait_for_timeout(300)
        for t in times:
            page.evaluate(f"setTime({t})")
            page.screenshot(path=str(out / f"{vid}_{t:05.1f}.png"))
        b.close()
    print("cues", j["cues"], "dur", round(j["d"], 1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--preview", nargs="+")
    a = ap.parse_args()
    if a.preview:
        preview(a.preview[0], [float(x) for x in a.preview[1:]])
        sys.exit()
    CLIPS.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs() if not a.only or j["vid"] in a.only]
    todo.sort(key=lambda j: -j["d"])
    with ProcessPoolExecutor(a.workers) as ex:
        for r in ex.map(render, todo):
            print(r, flush=True)

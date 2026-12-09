"""Build the final video: presenter open -> narrated slides -> presenter close -> end card, plus music and SRT.

python assemble.py --open <clip.mp4> --close <clip.mp4> [--music <bed.flac>]
Output: out/video.mp4, out/video.srt
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

import soundfile as sf

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
LANG = os.environ.get("VLANG", "tr")  # VLANG=en: scenes_en.py, audio_en/, out_en/
if LANG == "en":
    from scenes_en import SEGMENTS
else:
    from scenes import SEGMENTS
AUDIO = HERE / ("audio_en" if LANG == "en" else "audio")

OUT = HERE / ("out_en" if LANG == "en" else "out")
CLIPS = OUT / "clips"
CLIPS.mkdir(parents=True, exist_ok=True)
FPS = 30
LEAD, TAIL = 0.15, 0.45
OPEN_TEXT = "Anthropic agentları öldürdü mü? Herkes öyle diyor. Ben konuşmadım, ölçtüm."
CLOSE_TEXT = "Kodu ve bütün logları açıklamaya koydum. Kendin koş, sonucu yorumlara yaz. Görüşürüz."
if LANG == "en":
    OPEN_TEXT = "Did Anthropic kill agents? Everyone says so. I didn't just talk about it, I measured it."
    CLOSE_TEXT = "The code and all the logs are in the description. Run it yourself, and post your results in the comments. See you."
SKIP_NARRATION = {"close_repo"}  # the presenter says it


def ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


ENC = ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "19", "-pix_fmt", "yuv420p", "-r", FPS,
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


def slide_clip(img, wav, dst, d):
    n = int(d * FPS)
    vf = (f"scale=3840:2160,zoompan=z='1+0.025*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={FPS},"
          f"fade=t=in:st=0:d=0.25,fade=t=out:st={d - 0.25:.3f}:d=0.25")
    if wav:
        ms = int(LEAD * 1000)
        af = f"adelay={ms}|{ms},apad,atrim=0:{d:.3f},aformat=sample_rates=48000:channel_layouts=stereo"
        ff("-loop", 1, "-framerate", FPS, "-t", f"{d:.3f}", "-i", img, "-i", wav,
           "-filter_complex", f"[0]{vf}[v];[1]{af}[a]", "-map", "[v]", "-map", "[a]", "-t", f"{d:.3f}", *ENC, dst)
    else:
        ff("-loop", 1, "-framerate", FPS, "-t", f"{d:.3f}", "-i", img, "-f", "lavfi", "-t", f"{d:.3f}",
           "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", f"[0]{vf}[v]", "-map", "[v]", "-map", "1:a",
           "-t", f"{d:.3f}", *ENC, dst)


def presenter_clip(src, dst):
    d = dur(src)
    ff("-i", src, "-vf", f"crop=960:540,scale=1920:1080:flags=lanczos,fps={FPS},fade=t=in:st=0:d=0.2,fade=t=out:st={d - 0.25:.3f}:d=0.25",
       "-af", "aformat=sample_rates=48000:channel_layouts=stereo", *ENC, dst)


def srt_time(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"


def split_sentences(t):
    return [p for p in re.split(r"(?<=[.?!:])\s+", t.strip()) if p]


ap = argparse.ArgumentParser()
ap.add_argument("--open", required=True)
ap.add_argument("--close", required=True)
ap.add_argument("--music")
ap.add_argument("--music-volume", type=float, default=0.07)
ap.add_argument("--anim", action="store_true", help="use clips already rendered by render_anim.py")
args = ap.parse_args()

timeline = []  # (clip path, duration, subtitle text, speech start offset, speech length)
p = CLIPS / "000_open.mp4"
presenter_clip(args.open, p)
timeline.append((p, dur(p), OPEN_TEXT, 0.2, dur(p) - 0.6))

for n, (vid, text) in enumerate(SEGMENTS):
    if vid in SKIP_NARRATION:
        continue
    wav = AUDIO / f"{n:02d}_{vid}.wav"
    a = sf.info(str(wav)).duration
    d = LEAD + a + TAIL
    p = CLIPS / f"{n + 1:03d}_{vid}.mp4"
    if not args.anim:
        slide_clip(HERE / "frames" / f"{vid}.png", wav, p, d)
    timeline.append((p, dur(p), text, LEAD, a))
    print(f"{vid} {d:.1f}s", flush=True)

p = CLIPS / "900_close.mp4"
presenter_clip(args.close, p)
timeline.append((p, dur(p), CLOSE_TEXT, 0.2, dur(p) - 0.8))
p = CLIPS / "999_endcard.mp4"
if not args.anim:
    slide_clip(HERE / "frames" / "close_repo.png", None, p, 5.0)
timeline.append((p, 5.0, "", 0, 0))

(CLIPS / "list.txt").write_text("".join(f"file '{c[0].name}'\n" for c in timeline), encoding="utf-8")
speech = OUT / "speech.mp4"
ff("-f", "concat", "-safe", 0, "-i", CLIPS / "list.txt", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", *ENC, speech)

final = OUT / "video.mp4"
total = dur(speech)
if args.music:
    ff("-i", speech, "-stream_loop", -1, "-i", args.music, "-filter_complex",
       f"[1]aformat=sample_rates=48000:channel_layouts=stereo,volume={args.music_volume},atrim=0:{total:.3f},"
       f"afade=t=in:d=2,afade=t=out:st={total - 4:.3f}:d=4[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
       "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final)
else:
    ff("-i", speech, "-c", "copy", "-movflags", "+faststart", final)

# Subtitles: sentences spread over each clip's speech by character count.
lines, t0, k = [], 0.0, 1
for clip, d, text, off, length in timeline:
    sents = split_sentences(text)
    total_chars = sum(len(s) for s in sents) or 1
    t = t0 + off
    for s in sents:
        L = length * len(s) / total_chars
        lines.append(f"{k}\n{srt_time(t)} --> {srt_time(t + L)}\n{s}\n")
        k += 1
        t += L
    t0 += d
(OUT / "video.srt").write_text("\n".join(lines), encoding="utf-8")
print(f"done: {final} ({total / 60:.1f} min)")

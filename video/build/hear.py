"""Transcribe the audio of media files with Whisper (Turkish).  python hear.py a.mp4 b.wav"""
import subprocess
import sys

import numpy as np
import torch
from transformers import pipeline

asr = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo",
               device="cuda" if "--cpu" not in sys.argv else "cpu",
               torch_dtype=torch.float16 if "--cpu" not in sys.argv else torch.float32)
for f in [a for a in sys.argv[1:] if not a.startswith("--")]:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(pcm, dtype=np.float32)
    t = asr({"raw": a, "sampling_rate": 16000}, generate_kwargs={"language": "turkish", "task": "transcribe"})["text"]
    print(f"{f} ({len(a)/16000:.1f}s): {t.strip()}")

"""Background bed with ACE-Step via the videogen helper. Run with ComfyUI's embedded python or system python.
python make_music.py <seconds> <seed>"""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\work\labs\videogen")
from music import generate_music

TAGS = ("lofi electronic, minimal tech documentary background, instrumental, soft warm synth pads, mellow electric "
        "piano, gentle sidechained pulse, light hip hop drums, low energy, unobtrusive, steady, no vocals, clean mix")
seconds, seed = float(sys.argv[1]), int(sys.argv[2])
out = Path(__file__).parent / "out"
out.mkdir(exist_ok=True)
generate_music(TAGS, "[Instrumental]", seconds, 88, "D major", seed, out / f"music_{seed}.flac")

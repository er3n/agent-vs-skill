"""Render every visual id in scenes.py to frames/<id>.png with headless Chrome."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scenes import SEGMENTS

HERE = Path(__file__).parent
OUT = HERE / "frames"
OUT.mkdir(exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
only = set(sys.argv[1:])

ids = list(dict.fromkeys(v for v, _ in SEGMENTS))
for vid in ids:
    if only and vid not in only:
        continue
    url = (HERE / "slides.html").as_uri() + "#" + vid
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1920,1080", f"--screenshot={OUT / (vid + '.png')}", "--virtual-time-budget=1500",
                    f"--user-data-dir={HERE / '.chrome'}", url], capture_output=True, timeout=60)
    print(vid, (OUT / (vid + ".png")).exists())

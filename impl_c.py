"""C. General harness + skill: Claude Code (headless) with the sikayet-yonlendirme skill.

Claude Code runs against the same local model through the measuring proxy, with a clean config
directory (no user CLAUDE.md, memory, plugins or MCP servers), so only the harness and the skill count.
"""
import json
import os
import subprocess
from pathlib import Path

from common import MODEL, PROXY

ROOT = Path(__file__).parent
WORK = ROOT / "c_workspace"
HOME = ROOT / "c_home"
HOME.mkdir(exist_ok=True)


def env():
    e = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE"))}
    e.update({
        "ANTHROPIC_BASE_URL": PROXY,
        "ANTHROPIC_API_KEY": "local",
        "ANTHROPIC_MODEL": MODEL,
        "ANTHROPIC_DEFAULT_HAIKU_MODEL": MODEL,
        "ANTHROPIC_DEFAULT_SONNET_MODEL": MODEL,
        "ANTHROPIC_DEFAULT_OPUS_MODEL": MODEL,
        "CLAUDE_CONFIG_DIR": str(HOME),
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "DISABLE_AUTOUPDATER": "1",
    })
    return e


def run(text):
    p = subprocess.run(
        ["claude", "-p", f"Bu müşteri şikayetini yönlendir:\n{text}",
         "--output-format", "json", "--max-turns", "8",
         "--allowedTools", "Skill", "Read", "Bash(python:*)"],
        cwd=WORK, env=env(), capture_output=True, text=True, encoding="utf-8", timeout=600,
    )
    try:
        out = json.loads(p.stdout)
    except Exception:
        out = {"raw": p.stdout[-500:], "stderr": p.stderr[-500:]}
    return {"num_turns": out.get("num_turns"), "result": str(out.get("result", out))[:300],
            "permission_denials": out.get("permission_denials")}

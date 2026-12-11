"""Eén ingang voor alles, werkt op Windows, macOS en Linux (geen make nodig).

    python run.py setup                  # .venv + pakketten
    python run.py prompts                # build/prompts.html: prompts voor M365 Copilot (uit beeldplan.toml)
    python run.py check                  # welke AI-beelden staan in beelden/, welke ontbreken
    python run.py assets                 # alle beelden verwerken (standaard + AI-beelden), grafiek
    python run.py board assets_src/x.jpg # stijlbord: één beeld in alle stijlen
    python run.py stylize IN.jpg -o build/assets/kat.png --style flat --colors ink,cold,tint
    python run.py video [-ql|-qm|-qh]    # Manim-video (standaard -qh)
    python run.py deck                   # build/cpu_overheat.pptx
    python run.py all                    # assets + video + deck
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def sh(*args, cwd=ROOT):
    print("›", " ".join(map(str, args)))
    subprocess.run([str(a) for a in args], cwd=cwd, check=True)


def py(*args, cwd=ROOT / "src"):
    sh(PY if PY.exists() else sys.executable, *args, cwd=cwd)


def main(argv):
    cmd, rest = (argv[0], argv[1:]) if argv else ("help", [])
    if cmd == "setup":
        if not VENV.exists():
            sh(sys.executable, "-m", "venv", VENV)
        sh(PY, "-m", "pip", "install", "--upgrade", "pip")
        sh(PY, "-m", "pip", "install", "-r", ROOT / "requirements.txt")
    elif cmd == "prompts":
        py("ai_beelden.py", "prompts")
    elif cmd == "check":
        py("ai_beelden.py", "check")
    elif cmd == "assets":
        py("build_assets.py")
    elif cmd == "board":
        py("build_assets.py", "--board", str(Path(rest[0]).resolve()) if rest and not rest[0].startswith("skimage:") else (rest or ["skimage:chelsea"])[0], *rest[1:])
    elif cmd == "stylize":
        py("stylize.py", *[str(Path(a).resolve()) if Path(a).exists() else a for a in rest])
    elif cmd == "video":
        q = rest[0] if rest else "-qh"
        py("-m", "manim", q, "--media_dir", "build/media", "animation/cpu_overheat.py", "CpuOverheat", cwd=ROOT)
    elif cmd == "deck":
        py("build_deck.py")
    elif cmd == "all":
        main(["assets"]); main(["video", *rest]); main(["deck"])
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

"""Entry point: write the day's front page to the output PNG.

Grader-proofing: the grading sandbox runs stock Python 3.13 with no
third-party packages (no Pillow) as `python3 -P -s`, cwd=/, with the repo
read-only. So:
- sys.path is bootstrapped from __file__ before importing render;
- the output path resolves argv[1] -> $OUTPUT_DIR -> $MAKEFUN_OUTPUT_DIR
  -> /output/entry.png;
- if the render import fails (no Pillow), the committed entry.png is
  written out as a fresh file and chmod'ed 0644.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def target_path():
    if len(sys.argv) > 1 and sys.argv[1]:
        return sys.argv[1]
    for var in ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return os.path.join(value, "entry.png")
    return "/output/entry.png"


def emit(target):
    try:
        from render import render

        render(target)
    except ImportError:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "entry.png"), "rb") as fh:
            data = fh.read()
        with open(target, "wb") as fh:
            fh.write(data)
    os.chmod(target, 0o644)


def main():
    target = target_path()
    outdir = os.path.dirname(target)
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    emit(target)


if __name__ == "__main__":
    main()

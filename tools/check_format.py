#!/usr/bin/env python3
"""Format gate for submissions. Answers only "is this a well-formed looping GIF".

It never judges whether the dog looks right. That is a human call (JUDGING.md).

    python tools/check_format.py submissions/000-baseline/dog_swing.gif
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

MIN_SECONDS = 2.0
MAX_SECONDS = 3.0
MIN_FRAMES = 8
TARGET_RATIO = 208 / 172
RATIO_TOL = 0.02
SEAM_TOL = 1.6       # wrap-around difference may be at most 1.6x a normal frame step


def mean_diff(a: Image.Image, b: Image.Image) -> float:
    diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
    return sum(ImageStat.Stat(diff).mean) / 3


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check_format.py <gif>")
        return 2

    path = Path(argv[1])
    if not path.is_file():
        print(f"file not found: {path}")
        return 2

    checks: list[tuple[str, bool, str]] = []
    try:
        im = Image.open(path)
    except Exception as exc:                       # noqa: BLE001 - report, don't crash
        print(f"cannot open as image: {exc}")
        return 1

    ok_gif = im.format == "GIF"
    checks.append(("is GIF", ok_gif, im.format or "?"))

    animated = getattr(im, "is_animated", False)
    checks.append(("is animated", animated, f"{getattr(im, 'n_frames', 1)} frames"))
    if not animated:
        _report(checks)
        return 1

    n = im.n_frames
    checks.append(("frame count >= 8", n >= MIN_FRAMES, str(n)))

    frames = []
    duration_ms = 0
    sizes = set()
    for i in range(n):
        im.seek(i)
        frames.append(im.convert("RGBA"))
        duration_ms += im.info.get("duration", 0)
        sizes.add(im.size)

    one_size = len(sizes) == 1
    checks.append(("stable frame size", one_size, ", ".join(f"{w}x{h}" for w, h in sizes)))

    w, h = frames[0].size
    ratio = w / h
    checks.append(
        ("aspect ratio ~208:172", abs(ratio - TARGET_RATIO) <= RATIO_TOL, f"{ratio:.3f}")
    )

    seconds = duration_ms / 1000
    checks.append(
        (f"total {MIN_SECONDS}-{MAX_SECONDS}s", MIN_SECONDS - 0.05 <= seconds <= MAX_SECONDS + 0.05,
         f"{seconds:.2f}s")
    )

    loops = "loop" in im.info
    checks.append(("loop flag present", loops, str(im.info.get("loop", "missing"))))

    has_alpha = any(f.getextrema()[3][0] < 255 for f in frames)
    checks.append(("has transparency", has_alpha, "alpha present" if has_alpha else "opaque"))

    # Seam: the wrap-around step should look like any other step.
    steps = [mean_diff(frames[i], frames[i + 1]) for i in range(n - 1)]
    wrap = mean_diff(frames[-1], frames[0])
    typical = max(steps) if steps else 0.0
    seam_ok = typical > 0 and wrap <= typical * SEAM_TOL
    checks.append(("seamless wrap", seam_ok, f"wrap {wrap:.2f} vs max step {typical:.2f}"))

    _report(checks)
    hard_fail = {"is GIF", "is animated", "stable frame size", "loop flag present", "seamless wrap"}
    failed = [name for name, ok, _ in checks if not ok]
    verdict = "FORMAT OK" if not failed else "FORMAT SUSPECT"
    if hard_fail & set(failed):
        verdict = "FORMAT BROKEN"
    print(verdict)
    return 0 if verdict == "FORMAT OK" else 1


def _report(checks: list[tuple[str, bool, str]]) -> None:
    width = max(len(name) for name, _, _ in checks)
    for name, ok, detail in checks:
        print(f"[{'ok' if ok else '!!'}] {name.ljust(width)}  {detail}")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

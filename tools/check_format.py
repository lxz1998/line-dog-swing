#!/usr/bin/env python3
"""Format gate for submissions. Answers only two questions:

1. Is this a well-formed looping GIF?
2. Does the submission directory carry a complete `meta.json`?

It never judges whether the dog looks right. That is a human call (JUDGING.md).

    python tools/check_format.py submissions/000-baseline/dog_swing.gif
    python tools/check_format.py submissions/000-baseline

Passing a directory checks `dog_swing.gif` (or the only .gif inside) plus
`meta.json`. The meta check is advisory: it never changes FORMAT OK/SUSPECT.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

MIN_SECONDS = 2.0
MAX_SECONDS = 3.0
MIN_FRAMES = 8
TARGET_RATIO = 208 / 172
RATIO_TOL = 0.02
SEAM_TOL = 1.6       # wrap-around difference may be at most 1.6x a normal frame step

REQUIRED_META_KEYS = (
    "id",
    "method",
    "model",
    "model_claimed",
    "channel",
    "tools",
    "reconstructed",
    "attempts",
    "self_verdict",
    "human_verdict",
)
CHANNELS = {"free-web", "paid-web", "api", "relay", "local", "unknown"}
RECONSTRUCTED = {"none", "partial", "code-not-received"}
VERDICTS = {"pending", "pass", "fail"}


def mean_diff(a: Image.Image, b: Image.Image) -> float:
    diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
    return sum(ImageStat.Stat(diff).mean) / 3


def check_gif(path: Path) -> int:
    """Print per-check lines for one GIF; return 0 when FORMAT OK, else 1."""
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
        print("FORMAT BROKEN")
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


def check_meta(path: Path) -> list[str]:
    """Return human-readable problems with one meta.json (empty list = fine)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:                       # noqa: BLE001 - report, don't crash
        return [f"not valid JSON: {exc}"]
    if not isinstance(data, dict):
        return ["top level is not a JSON object"]

    problems = [f"missing key: {k}" for k in REQUIRED_META_KEYS if k not in data]
    channel = data.get("channel")
    if "channel" in data and channel not in CHANNELS:
        problems.append(f"channel must be one of {sorted(CHANNELS)}, got {channel!r}")
    recon = data.get("reconstructed")
    if "reconstructed" in data and recon not in RECONSTRUCTED:
        problems.append(f"reconstructed must be one of {sorted(RECONSTRUCTED)}, got {recon!r}")
    verdict = data.get("human_verdict")
    if "human_verdict" in data and verdict not in VERDICTS:
        problems.append(f"human_verdict must be one of {sorted(VERDICTS)}, got {verdict!r}")
    if "tools" in data and not isinstance(data["tools"], list):
        problems.append("tools must be a list")
    if recon == "partial" and not data.get("reconstruction_note"):
        problems.append("reconstructed is 'partial' but reconstruction_note is empty")
    return problems


def report_meta(meta: Path | None) -> None:
    if meta is None or not meta.is_file():
        print("[!!] meta.json".ljust(34) + "not found")
        print("META MISSING")
        return
    problems = check_meta(meta)
    if problems:
        print("[!!] meta.json".ljust(34) + "; ".join(problems))
        print("META INCOMPLETE")
    else:
        print("[ok] meta.json".ljust(34) + "required keys present")
        print("META OK")


def _report(checks: list[tuple[str, bool, str]]) -> None:
    width = max(len(name) for name, _, _ in checks)
    for name, ok, detail in checks:
        print(f"[{'ok' if ok else '!!'}] {name.ljust(width)}  {detail}")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check_format.py <gif|submission-dir>")
        return 2

    target = Path(argv[1])
    if target.is_dir():
        meta: Path | None = target / "meta.json"
        gif = target / "dog_swing.gif"
        if not gif.is_file():
            gifs = sorted(target.glob("*.gif"))
            if len(gifs) != 1:
                print(f"no dog_swing.gif and not exactly one .gif in {target}")
                return 2
            gif = gifs[0]
    else:
        gif = target
        meta = gif.parent / "meta.json"

    code = check_gif(gif)
    if code == 2:
        return 2
    report_meta(meta)
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

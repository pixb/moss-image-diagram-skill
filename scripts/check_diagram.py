"""Lightweight gate for generated diagrams: size, solid background, optional OCR labels."""
from __future__ import annotations

import argparse
import os
import re
import subprocess
from itertools import combinations
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    raise SystemExit("Pillow is required; run this with a Python interpreter that has Pillow installed")


def corner_colors(image: Image.Image) -> list[tuple[int, ...]]:
    width, height = image.size
    points = [(2, 2), (width - 3, 2), (2, height - 3), (width - 3, height - 3)]
    return [image.getpixel(point)[:3] for point in points]


def max_channel_delta(colors: list[tuple[int, ...]]) -> int:
    return max(
        max(abs(a - b) for a, b in zip(first, second))
        for first, second in combinations(colors, 2)
    )


def edge_outliers(
    image: Image.Image, reference: tuple[int, ...], tolerance: int
) -> tuple[int, int]:
    width, height = image.size
    outliers = 0
    total = 0
    for i in range(1, 40):
        x = int(width * i / 40)
        for point in ((x, 2), (x, height - 3)):
            color = image.getpixel(point)[:3]
            total += 1
            if max(abs(a - b) for a, b in zip(color, reference)) > tolerance:
                outliers += 1
    return outliers, total


def extract_quoted(text: str) -> list[str]:
    pattern = re.compile(r'“([^”]+)”|「([^」]+)」|"([^"]+)"')
    result = []
    for match in pattern.finditer(text):
        value = next((group for group in match.groups() if group), None)
        if value and len(value.strip()) >= 2:
            result.append(value.strip())
    return result


def normalize(text: str) -> str:
    return re.sub(r"\s+", "", text).lower()


def run_ocr(image: Path, tessdata: Path, langs: str) -> str:
    binary = Path("/usr/bin/tesseract")
    command = [str(binary) if binary.is_file() else "tesseract", str(image), "stdout", "-l", langs]
    environment = {"TESSDATA_PREFIX": str(tessdata)}
    for key in ("PATH", "HOME", "LANG", "LC_ALL"):
        if key in os.environ:
            environment[key] = os.environ[key]
    completed = subprocess.run(command, capture_output=True, text=True, env=environment, check=False)
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip()[:300] or "tesseract failed")
    return completed.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description="Lightweight gate: size, solid background, optional OCR labels")
    parser.add_argument("image", help="PNG to inspect")
    parser.add_argument("--width", type=int, default=1936)
    parser.add_argument("--height", type=int, default=1088)
    parser.add_argument("--tolerance", type=int, default=12)
    parser.add_argument("--skip-background", action="store_true", help="Skip the solid-background check for gradient covers")
    parser.add_argument("--ocr-prompt", help="Prompt file; quoted strings are checked with OCR")
    parser.add_argument("--tessdata", default=str(Path.home() / ".local/share/tessdata"))
    parser.add_argument("--langs", default="eng+chi_sim")
    parser.add_argument("--strict", action="store_true", help="Treat missing OCR labels as failures")
    args = parser.parse_args()

    path = Path(args.image)
    if not path.is_file():
        raise SystemExit(f"image not found: {path}")
    image = Image.open(path).convert("RGB")
    issues: list[str] = []

    if image.size != (args.width, args.height):
        issues.append(f"size {image.size[0]}x{image.size[1]}, expected {args.width}x{args.height}")
    if image.size[0] % 16 or image.size[1] % 16:
        issues.append("side lengths are not multiples of 16")

    if not args.skip_background:
        corners = corner_colors(image)
        delta = max_channel_delta(corners)
        if delta > args.tolerance:
            issues.append(f"corner colour delta {delta} > {args.tolerance}: possible checkerboard or non-solid background")
        outliers, total = edge_outliers(image, corners[0], args.tolerance)
        if outliers > 2:
            issues.append(f"{outliers}/{total} top/bottom edge samples deviate from the base colour: possible checkerboard")
        print(
            f"[check] {path.name} {image.size[0]}x{image.size[1]} "
            f"corner delta {delta}, edge deviations {outliers}/{total}"
        )
    else:
        print(f"[check] {path.name} {image.size[0]}x{image.size[1]} background check skipped")

    if args.ocr_prompt:
        source = Path(args.ocr_prompt)
        if not source.is_file():
            raise SystemExit(f"prompt file not found: {source}")
        labels = extract_quoted(source.read_text(encoding="utf-8"))
        try:
            ocr = normalize(run_ocr(path, Path(args.tessdata), args.langs))
        except (OSError, RuntimeError) as error:
            print(f"[ocr] OCR SKIPPED: {error}; labels not verified")
            if args.strict:
                issues.append(f"OCR unavailable in strict mode: {error}")
            ocr = None
        if ocr is not None:
            missing = [label for label in labels if normalize(label) not in ocr]
            print(f"[ocr] {len(labels)} labels, {len(labels) - len(missing)} found, {len(missing)} missing")
            for label in missing:
                print(f"  {'FAIL' if args.strict else 'WARN'} label not recognised: {label[:60]}")
            if args.strict and missing:
                issues.append(f"OCR missing {len(missing)} labels")

    if issues:
        for issue in issues:
            print(f"  FAIL {issue}")
        return 1
    print("  gate passed (arrow direction and extra connectors still need manual inspection)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

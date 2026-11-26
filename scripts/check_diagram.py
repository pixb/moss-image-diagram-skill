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
    raise SystemExit("需要 Pillow；请用 ComfyUI 的 python 执行：/home/pix/work/ComfyUI/.venv/bin/python")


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
    pattern = re.compile(r'"([^"]+)"|「([^」]+)」|"([^"]+)"')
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
    parser = argparse.ArgumentParser(description="技术图轻量门禁：尺寸、纯色背景、可选 OCR 标签")
    parser.add_argument("image", help="要检查的 PNG")
    parser.add_argument("--width", type=int, default=1936)
    parser.add_argument("--height", type=int, default=1088)
    parser.add_argument("--tolerance", type=int, default=12)
    parser.add_argument("--skip-background", action="store_true", help="渐变封面跳过纯色背景检查")
    parser.add_argument("--ocr-prompt", help="提示词文件；抽取其中引号内文字做 OCR 校验")
    parser.add_argument("--tessdata", default=str(Path.home() / ".local/share/tessdata"))
    parser.add_argument("--langs", default="eng+chi_sim")
    parser.add_argument("--strict", action="store_true", help="OCR 缺字也算失败")
    args = parser.parse_args()

    path = Path(args.image)
    if not path.is_file():
        raise SystemExit(f"找不到图片：{path}")
    image = Image.open(path).convert("RGB")
    issues: list[str] = []

    if image.size != (args.width, args.height):
        issues.append(f"尺寸 {image.size[0]}x{image.size[1]}，期望 {args.width}x{args.height}")
    if image.size[0] % 16 or image.size[1] % 16:
        issues.append("边长不是 16 的倍数")

    if not args.skip_background:
        corners = corner_colors(image)
        delta = max_channel_delta(corners)
        if delta > args.tolerance:
            issues.append(f"四角色差 {delta} > {args.tolerance}：疑似棋盘格或非纯色背景")
        outliers, total = edge_outliers(image, corners[0], args.tolerance)
        if outliers > 2:
            issues.append(f"上下边缘有 {outliers}/{total} 个采样点偏离基准色：疑似棋盘格背景")
        print(
            f"[check] {path.name} {image.size[0]}x{image.size[1]} "
            f"四角色差 {delta} 边缘偏离 {outliers}/{total}"
        )
    else:
        print(f"[check] {path.name} {image.size[0]}x{image.size[1]} 背景检查已跳过")

    if args.ocr_prompt:
        source = Path(args.ocr_prompt)
        if not source.is_file():
            raise SystemExit(f"找不到提示词：{source}")
        labels = extract_quoted(source.read_text(encoding="utf-8"))
        try:
            ocr = normalize(run_ocr(path, Path(args.tessdata), args.langs))
        except (OSError, RuntimeError) as error:
            issues.append(f"OCR 不可用：{error}")
            ocr = ""
        missing = [label for label in labels if normalize(label) not in ocr]
        print(f"[ocr] 标签 {len(labels)} 个，命中 {len(labels) - len(missing)}，缺失 {len(missing)}")
        for label in missing:
            print(f"  {'FAIL' if args.strict else 'WARN'} 标签未识别：{label[:60]}")
        if args.strict and missing:
            issues.append(f"OCR 缺失 {len(missing)} 个标签")

    if issues:
        for issue in issues:
            print(f"  FAIL {issue}")
        return 1
    print("  门禁通过（箭头与多余连线仍需人工验收）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

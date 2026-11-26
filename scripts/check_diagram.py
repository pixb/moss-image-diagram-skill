from __future__ import annotations

import argparse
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


def main() -> int:
    parser = argparse.ArgumentParser(description="技术图轻量门禁：尺寸与纯色背景")
    parser.add_argument("image", help="要检查的 PNG")
    parser.add_argument("--width", type=int, default=1936)
    parser.add_argument("--height", type=int, default=1088)
    parser.add_argument("--tolerance", type=int, default=12)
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
    if issues:
        for issue in issues:
            print(f"  FAIL {issue}")
        return 1
    print("  门禁通过（文字与箭头仍需人工验收）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

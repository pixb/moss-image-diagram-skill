#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from compile_prompt import compile_prompt


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile a MOSS-Image diagram prompt and generate images with ComfyUI")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--draft", help="Editable layout draft JSON (abs / xyxy + width/height)")
    source.add_argument("--prompt", help="Prose caption text file used verbatim")
    parser.add_argument("--negative", default=str(ROOT / "assets/negatives/hybrid.txt"))
    parser.add_argument("--workflow", default=str(ROOT / "assets/workflows/comfyui_25step_spectrum.json"))
    parser.add_argument("--seed", type=int, default=101)
    parser.add_argument("--seeds", type=int, default=1)
    parser.add_argument("--outdir", default=".")
    parser.add_argument("--name", default="diagram")
    parser.add_argument("--server", help="ComfyUI address; overrides .env when provided")
    parser.add_argument("--env-file", help="Explicit path to a .env file")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    prompt_out = outdir / f"{args.name}_prompt.txt"
    negative_out = outdir / f"{args.name}_negative.txt"

    if args.draft:
        draft_path = Path(args.draft)
        draft = json.loads(draft_path.read_text(encoding="utf-8"))
        compiled = compile_prompt(draft)
        prompt_out.write_text(compiled + "\n", encoding="utf-8")
        shutil.copyfile(draft_path, outdir / f"{args.name}_draft.json")
        print(f"[diagram] canvas {draft['width']}x{draft['height']} - keep generation resolution identical")
        print(f"[diagram] compiled layout -> {prompt_out}")
    else:
        shutil.copyfile(args.prompt, prompt_out)
        print(f"[diagram] prose prompt -> {prompt_out}")

    shutil.copyfile(args.negative, negative_out)

    command = [
        sys.executable, str(HERE / "comfy_run.py"),
        "--workflow", args.workflow,
        "--positive", str(prompt_out),
        "--negative", str(negative_out),
        "--seed", str(args.seed),
        "--seeds", str(args.seeds),
        "--outdir", str(outdir),
        "--name", args.name,
        "--timeout", str(args.timeout),
    ]
    if args.server:
        command += ["--server", args.server]
    if args.env_file:
        command += ["--env-file", args.env_file]
    if args.dry_run:
        command.append("--dry-run")
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())

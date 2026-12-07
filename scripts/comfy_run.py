#!/usr/bin/env python3
"""comfy_run.py — submit an API-format workflow to a ComfyUI server and download the image.

The usual pipeline still requires pressing Queue in ComfyUI by hand; this script closes
that last step: load an API-format workflow, replace the positive/negative prompts and
seed, submit, wait for completion, and download the result.

Usage:

    # Most common: change the prompt, pin the seed, write into an output folder
    python3 comfy_run.py --workflow assets/workflows/comfyui_25step_spectrum.json \
        --positive prompt.txt --negative neg.txt --seed 12345 \
        --outdir out

    # Sweep eight seeds (same prompt)
    python3 comfy_run.py --workflow ... --positive prompt.txt --seeds 8 --outdir out

    # Only print which nodes would change (no submission) — check the node mapping first
    python3 comfy_run.py --workflow ... --positive prompt.txt --dry-run

Why not call the API directly: the KSampler positive/negative inputs are links
(`[node_id, slot]`), and the seed may be wired to a `Seed (rgthree)` node. This script
follows those links to the real target nodes, so changing node ids in the workflow does
not break it.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from config import resolve_server

SAMPLERS = ("KSampler", "KSamplerAdvanced", "SamplerCustom")
SEED_HOLDERS = ("Seed (rgthree)", "Seed", "PrimitiveNode", "ImpactWildcardProcessor")


def load_text(value: str) -> str:
    """`--positive` may be a file path or a literal string."""
    if os.path.isfile(value):
        with open(value, encoding="utf-8") as f:
            return f.read().strip()
    return value


def find(wf: dict, types: tuple[str, ...]) -> str | None:
    for nid, node in wf.items():
        if node.get("class_type") in types:
            return nid
    return None


def resolve_link(wf: dict, link) -> tuple[str, int] | None:
    """Resolve a `[node_id, slot]` link into (node_id, slot); None if it is not a link."""
    if isinstance(link, list) and len(link) == 2 and isinstance(link[0], (str, int)):
        return str(link[0]), int(link[1])
    return None


def apply(wf: dict, positive: str | None, negative: str | None,
          seed: int | None) -> list[str]:
    """Replace prompts and seed; return a human-readable list of changes."""
    notes: list[str] = []
    ks = find(wf, SAMPLERS)
    if not ks:
        raise SystemExit("ERROR no KSampler in the workflow; only common ComfyUI sampling workflows are supported")
    ins = wf[ks]["inputs"]
    for key, text in (("positive", positive), ("negative", negative)):
        if text is None:
            continue
        link = resolve_link(wf, ins.get(key))
        if link:
            tid = link[0]
            wf[tid].setdefault("inputs", {})["text"] = text
            notes.append(f"{key}: node #{tid} ({wf[tid].get('class_type')})")
        else:
            ins[key] = text
            notes.append(f"{key}: written into the KSampler itself")
    if seed is not None:
        link = resolve_link(wf, ins.get("seed"))
        if link:
            wf[link[0]].setdefault("inputs", {})["seed"] = seed
            notes.append(f"seed: node #{link[0]} ({wf[link[0]].get('class_type')})")
        else:
            ins["seed"] = seed
            notes.append("seed: written into the KSampler itself")
    return notes


def submit(server: str, wf: dict) -> str:
    body = json.dumps({"prompt": wf, "client_id": "moss-image-diagram-skill"}).encode()
    req = urllib.request.Request(f"{server}/prompt", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.load(r)["prompt_id"]
    except urllib.error.HTTPError as e:
        detail = e.read().decode()[:1500]
        raise SystemExit(f"ERROR ComfyUI rejected the workflow (HTTP {e.code}):\n{detail}")


def wait(server: str, pid: str, timeout: int) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(3)
        try:
            with urllib.request.urlopen(f"{server}/history/{pid}", timeout=30) as r:
                h = json.load(r)
        except Exception:                                     # noqa: BLE001
            continue
        if pid in h:
            return h[pid]
    raise SystemExit(f"ERROR timed out waiting for result ({timeout}s): {pid}")


def download(server: str, item: dict, outdir: str, name: str) -> str:
    q = urllib.parse.urlencode({"filename": item["filename"],
                                "subfolder": item.get("subfolder", ""),
                                "type": item.get("type", "output")})
    dst = os.path.join(outdir, name + os.path.splitext(item["filename"])[1])
    with urllib.request.urlopen(f"{server}/view?{q}", timeout=120) as r, open(dst, "wb") as f:
        shutil.copyfileobj(r, f)
    return dst


def run_one(server: str, wf_path: str, positive: str | None, negative: str | None,
            seed: int, outdir: str, name: str, timeout: int) -> str:
    with open(wf_path, encoding="utf-8") as f:
        wf = json.load(f)
    notes = apply(wf, positive, negative, seed)
    for n in notes:
        print(f"  {n}")
    pid = submit(server, wf)
    print(f"  prompt_id {pid}")
    hist = wait(server, pid, timeout)
    for _nid, out in (hist.get("outputs") or {}).items():
        for item in out.get("images", []):
            path = download(server, item, outdir, name)
            print(f"  -> {path}")
            return path
    raise SystemExit("ERROR completed but produced no output image")


def main() -> int:
    ap = argparse.ArgumentParser(description="Submit a workflow to a local ComfyUI and retrieve the image")
    ap.add_argument("--workflow", required=True, help="API-format workflow JSON")
    ap.add_argument("--positive", help="Positive prompt (string or file path)")
    ap.add_argument("--negative", help="Negative prompt (string or file path)")
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--seeds", type=int, help="Run N consecutive seeds starting at --seed")
    ap.add_argument("--server", help="ComfyUI address; overrides .env when provided")
    ap.add_argument("--env-file", help="Explicit path to a .env file")
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--name", default="moss")
    ap.add_argument("--timeout", type=int, default=600, help="Per-image wait limit in seconds")
    ap.add_argument("--dry-run", action="store_true", help="Only print which nodes would change; do not submit")
    args = ap.parse_args()

    try:
        server, source = resolve_server(args.server, args.env_file)
    except ValueError as e:
        raise SystemExit(f"ERROR invalid ComfyUI address: {e}")
    print(f"[comfy] server={server} (from {source})")

    pos = load_text(args.positive) if args.positive else None
    neg = load_text(args.negative) if args.negative else None

    try:
        with urllib.request.urlopen(f"{server}/system_stats", timeout=10) as r:
            stats = json.load(r)
        print(f"ComfyUI {stats['system'].get('comfyui_version','?')} ready")
    except Exception as e:                                    # noqa: BLE001
        raise SystemExit(f"ERROR cannot reach {server}: {e} (is ComfyUI running?)")

    if args.dry_run:
        with open(args.workflow, encoding="utf-8") as f:
            wf = json.load(f)
        for n in apply(wf, pos, neg, args.seed):
            print(f"  {n}")
        print("(--dry-run: nothing was submitted)")
        return 0

    os.makedirs(args.outdir, exist_ok=True)
    n = args.seeds or 1
    for i in range(n):
        seed = args.seed + i
        print(f"[comfy] run {i+1}/{n}  seed={seed}")
        run_one(server, args.workflow, pos, neg, seed, args.outdir,
                f"{args.name}_s{seed}", args.timeout)
    return 0


if __name__ == "__main__":
    sys.exit(main())

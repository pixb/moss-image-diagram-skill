#!/usr/bin/env python3
"""comfy_run.py — 直接把工作流送進本機 ComfyUI 生圖，並把結果抓回來。

到目前為止，這條產線還需要「你自己去 ComfyUI 按 Queue」。這支腳本把最後一段也接起來：
讀 API 格式的工作流、換掉正／負向提示詞與 seed、送出、等完成、下載圖片。

用法：

    # 最常用：改提示詞 + 固定 seed，輸出到指定資料夾
    python3 comfy_run.py --workflow assets/workflows/comfyui_25step_spectrum.json \\
        --positive prompt.txt --negative neg.txt --seed 12345 \\
        --outdir ~/Downloads/moss_out

    # 掃 8 個 seed（提示詞不變）
    python3 comfy_run.py --workflow ... --positive prompt.txt --seeds 8 --outdir out

    # 只印出對應到的節點（不送出）——先確認工作流結構沒改
    python3 comfy_run.py --workflow ... --positive prompt.txt --dry-run

為什麼不是「自己打 API」：KSampler 的正／負向是**連線**（`[node_id, slot]`），
seed 也可能連到 `Seed (rgthree)` 節點。這裡會順著連線找真正的目標節點，
所以工作流換了節點編號也不會壞。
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
    """`--positive` 可以給檔案路徑或直接給字串。"""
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
    """把 `[node_id, slot]` 連線解析成 (node_id, slot)；不是連線就回 None。"""
    if isinstance(link, list) and len(link) == 2 and isinstance(link[0], (str, int)):
        return str(link[0]), int(link[1])
    return None


def apply(wf: dict, positive: str | None, negative: str | None,
          seed: int | None) -> list[str]:
    """把提示詞與 seed 換掉，回傳做過的動作（給人看的）。"""
    notes: list[str] = []
    ks = find(wf, SAMPLERS)
    if not ks:
        raise SystemExit("ERROR 工作流裡找不到 KSampler，這支腳本只支援常見的 ComfyUI 取樣工作流")
    ins = wf[ks]["inputs"]
    for key, text in (("positive", positive), ("negative", negative)):
        if text is None:
            continue
        link = resolve_link(wf, ins.get(key))
        if link:
            tid = link[0]
            wf[tid].setdefault("inputs", {})["text"] = text
            notes.append(f"{key}: 節點 #{tid}（{wf[tid].get('class_type')}）")
        else:
            ins[key] = text
            notes.append(f"{key}: 寫進 KSampler 本身")
    if seed is not None:
        link = resolve_link(wf, ins.get("seed"))
        if link:
            wf[link[0]].setdefault("inputs", {})["seed"] = seed
            notes.append(f"seed: 節點 #{link[0]}（{wf[link[0]].get('class_type')}）")
        else:
            ins["seed"] = seed
            notes.append("seed: 寫進 KSampler 本身")
    return notes


def submit(server: str, wf: dict) -> str:
    body = json.dumps({"prompt": wf, "client_id": "moss-image-asset-skill"}).encode()
    req = urllib.request.Request(f"{server}/prompt", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.load(r)["prompt_id"]
    except urllib.error.HTTPError as e:
        detail = e.read().decode()[:1500]
        raise SystemExit(f"ERROR ComfyUI 拒絕了工作流（HTTP {e.code}）：\n{detail}")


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
    raise SystemExit(f"ERROR 等不到結果（{timeout}s）：{pid}")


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
            print(f"  → {path}")
            return path
    raise SystemExit("ERROR 完成但沒有輸出圖片")


def main() -> int:
    ap = argparse.ArgumentParser(description="送工作流到本機 ComfyUI 生圖並取回")
    ap.add_argument("--workflow", required=True, help="API 格式工作流 JSON")
    ap.add_argument("--positive", help="正向提示詞（字串或檔案路徑）")
    ap.add_argument("--negative", help="負向提示詞（字串或檔案路徑）")
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--seeds", type=int, help="連續跑 N 個 seed（seed 起始於 --seed）")
    ap.add_argument("--server", help="ComfyUI 地址；提供時優先於 .env")
    ap.add_argument("--env-file", help="明确指定 .env 路径")
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--name", default="moss")
    ap.add_argument("--timeout", type=int, default=600, help="單張等待上限（秒）")
    ap.add_argument("--dry-run", action="store_true", help="只印出會改哪些節點，不送出")
    args = ap.parse_args()

    try:
        server, source = resolve_server(args.server, args.env_file)
    except ValueError as e:
        raise SystemExit(f"ERROR ComfyUI 地址設定錯誤：{e}")
    print(f"[comfy] server={server} (from {source})")

    pos = load_text(args.positive) if args.positive else None
    neg = load_text(args.negative) if args.negative else None

    try:
        with urllib.request.urlopen(f"{server}/system_stats", timeout=10) as r:
            stats = json.load(r)
        print(f"ComfyUI {stats['system'].get('comfyui_version','?')} 就緒")
    except Exception as e:                                    # noqa: BLE001
        raise SystemExit(f"ERROR 連不上 {server}：{e}（ComfyUI 沒開？）")

    if args.dry_run:
        with open(args.workflow, encoding="utf-8") as f:
            wf = json.load(f)
        for n in apply(wf, pos, neg, args.seed):
            print(f"  {n}")
        print("（--dry-run：沒有送出）")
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

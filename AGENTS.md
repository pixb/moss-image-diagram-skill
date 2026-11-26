# AGENTS.md — moss-image-diagram-skill

给 agent 的执行摘要。完整说明见 `SKILL.md`。

## 什么时候进来

- 要用 MOSS-Image 生成带准确英文标签的架构图／信息图／海报
- 要写 MOSS-Image 长提示词，或把可编辑 Layout 草稿编译成模型提示词
- 已有 prompt/draft，要送本机 ComfyUI 生图并保存成品与提示词

## 不要在這裡做的事

- ❌ 去背／像素化／调色盘量化 → `moss-image-asset-skill`
- ❌ 要逐字精确可编辑的矢量图 → Mermaid／Excalidraw／代码
- ❌ 提示词写 `transparent background`

## 常用命令

```bash
S=.agents/skills/moss-image-diagram-skill/scripts
A=.agents/skills/moss-image-diagram-skill/assets
python3 $S/run_diagram.py --draft $A/layouts/prometheus_layout_draft.json \
  --outdir <dir> --name <name> --seed 101 --seeds 3
python3 $S/run_diagram.py --prompt <prose.txt> --outdir <dir> --name <name> --seeds 3
```

一条命令完成：编译／复制提示词 → 送 `comfy_run.py` → 下载 PNG → 保存 prompt/negative/draft 副本。
先 `--dry-run` 确认节点映射，再正式生图。

## 决策

- 要视觉自然、箭头语义正确 → 散文路线
- 要文字位置精确、可改框复用 → Layout 路线
- 两条路线都扫 3–5 个 seed 再挑成品。

## Gotchas

- 默认 negative 是 `assets/negatives/hybrid.txt`；官方短版会让浅底图出现棋盘格。
- 草稿 `abs`/`xyxy` + `width/height`（16 的倍数，本机 1936×1088），编译器输出 `abs_centralized`/`yxyx`。
- 箭头方向不可完全依赖 Layout；需人工验收。
- ComfyUI 直连 `CLIPTextEncode`，提示词原样传入；不要启用会改写 layout 的 prompt enhancer。
- 地址优先级 `--server` > 项目 `.env` 的 `COMFYUI_URL` > `http://192.168.1.8:8188`；启动时打印实际来源。

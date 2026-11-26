---
name: moss-image-diagram-skill
description: 用 MOSS-Image 生成文字准确、版面可控的技术图／架构图／信息图／海报；支持英文散文提示词与 JSON Layout（abs/xyxy 草稿编译为 abs_centralized/yxyx），本机 ComfyUI 出图并保存图片＋提示词＋可编辑草稿。Triggers: 架构图, 技术图, 信息图, 流程图, 海报, MOSS-Image 提示词, layout 提示词, 文字渲染, diagram, infographic, architecture diagram.
---

# /moss-image-diagram-skill

用 MOSS-Image 生成**带准确文字、版面可控的成品图**：架构图、信息图、海报、UI 示意。
与 `moss-image-asset-skill` 分工：那个负责把 PNG 变成像素素材（去背／降采样／量化），
本 skill 只负责**生成成品图本身**，不做后处理。

## 什么时候进来

- 要一张带准确英文标签的架构图／流程图／信息图／海报
- 要写 MOSS-Image 的长提示词或 JSON Layout 提示词
- 要扫多个 seed，挑一张文字与箭头最正确的图

## 不要在这里做的事

- ❌ 生成 ≤24px 像素素材、要去背／像素化／调色盘量化 → 用 `moss-image-asset-skill`
- ❌ 需要逐字精确、可编辑的矢量图 → 用 Mermaid／Excalidraw／代码画图；生图只适合示意图
- ❌ 提示词里写 `transparent background`（模型会画棋盘格）

## 两条路线

| 路线 | 何时用 | 输入 | 优点 | 短板 |
|---|---|---|---|---|
| 散文 caption | 要视觉自然、箭头语义正确 | `--prompt prose.txt` | 图标／箭头更自然 | 位置靠描述，复现性弱 |
| JSON Layout | 文字位置必须精确、要可编辑复用 | `--draft draft.json` | 文字与元素位置精准，草稿可改框重跑 | 箭头方向不可靠，需扫 seed |

不确定时先用散文；要重排／改字／对齐网格再用 Layout。

## 快速开始

```bash
S=.agents/skills/moss-image-diagram-skill/scripts
A=.agents/skills/moss-image-diagram-skill/assets

# Layout 路线：从示例草稿改框与文字
python3 $S/run_diagram.py \
  --draft $A/layouts/prometheus_layout_draft.json \
  --outdir prometheus --name arch --seed 101 --seeds 3

# 散文路线
python3 $S/run_diagram.py \
  --prompt prometheus/prompt.txt \
  --negative $A/negatives/hybrid.txt \
  --outdir prometheus --name arch_prose --seed 201 --seeds 3
```

产出：`<name>_s<seed>.png`、`<name>_prompt.txt`、`<name>_negative.txt`；
Layout 路线额外产出 `<name>_draft.json`。`--dry-run` 只检查节点映射与提示词，不送任务。

## 提示词规则

1. **描述成品图长什么样**，不要写「请帮我做一张…」；英文散文最稳。
2. **要显示的文字用引号原样写出**，保留大小写、标点与换行；换行用真实换行或 `\n` 自己控制。
3. **详细远胜简短**：官方消融 short 1081.70、detailed 1509.21、直接扩写 1541.45、**JSON Layout 1622.87 Elo**。
4. **背景写死单一纯色** + `no checkerboard`；negative 里加 `checkerboard, transparency pattern`。
5. negative **不要放泛化的 `text`**，改放 `text gibberish, misspelled words, random letters`，否则会否掉要的标签。
6. 尺寸边长须为 16 的倍数；本机工作流出图 1936×1088，草稿的 `width/height` 必须与之一致。
7. 本机 25 步 / CFG 2.5 / `er_sde` + Spectrum 加速；长提示词足够，不必加到 50 步。

## 验收

- 图片能打开、尺寸为 1936×1088，背景单一纯色、无棋盘格。
- 引号内文字拼写全部正确（人工看，模型偶尔把 `HTTP` 拼成 `HTTG`）。
- 箭头方向与元素关系符合意图（人工看）。
- 扫 3–5 个 seed 再挑：实测文字准确率高，但箭头语义只有部分 seed 正确。

## 参考

运行前按需读：

- `references/prompt-best-practices.md` — 官方规则与消融数据
- `references/layout-format.md` — 草稿／编译格式、坐标换算、常见错误
- `references/negative-prompts.md` — 三种 negative 的实测差异
- `references/case-study-prometheus.md` — Prometheus 架构图的完整实验记录

## Gotchas

- 官方短 negative 在浅底图上会画出棋盘格背景；本 skill 默认用 `assets/negatives/hybrid.txt`。
- Layout 草稿是 `abs`/`xyxy` + `width/height`；编译后才是 `abs_centralized`/`yxyx`，**不要手写中心坐标**。
- 官方编译器输出单行 JSON；重新格式化后再贴回可能破坏解析。
- ComfyUI 模板的 `enable_prompt_enhancer` 会改写提示词并丢掉 layout；本机直连 `CLIPTextEncode`，无此问题。
- 箭头方向是 Layout 的短板：`summary.caption` 里描述箭头只能改善，不能保证。

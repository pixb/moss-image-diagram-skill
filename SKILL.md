---
name: moss-image-diagram-skill
description: >-
  用 MOSS-Image 生成带准确文字、版面可控的图：架构图、信息图、流程图、图卡、海报、插画题图、UI 示意。支持英文散文提示词与 JSON Layout（abs/xyxy 草稿编译为 abs_centralized/yxyx），本机 ComfyUI 出图并保存图片＋提示词＋可编辑草稿。Triggers: 架构图, 技术图, 信息图, 流程图, 海报, 插画, MOSS-Image 提示词, layout 提示词, 文字渲染, diagram, infographic, poster, illustration.
license: MIT
author: pix
activation: /moss-image-diagram-skill
metadata:
  author: pix
  version: 0.3.0
  created: 2026-11-27
  last_reviewed: 2026-12-05
  review_interval_days: 90
  dependencies:
    - url: http://192.168.1.8:8188
      description: 默认本机 ComfyUI 地址；可由项目 .env 的 COMFYUI_URL 或 --server 覆盖，换机器不必改 skill
  schema_expectations:
    - url: http://192.168.1.8:8188
      description: ComfyUI API /prompt, /history/{id}, /view, /system_stats
  permissions:
    network:
      - 192.168.1.8:8188
provenance:
  maintainer: pix
  version: 0.3.0
  created: 2026-11-27
  source_references:
    - https://github.com/OpenMOSS/MOSS-Image
---

# /moss-image-diagram-skill

用 MOSS-Image 生成**带准确文字、版面可控的成品图**：架构图、信息图、海报、插画题图、UI 示意。
与 `moss-image-asset-skill` 分工：那个负责把 PNG 变成像素素材（去背／降采样／量化），
本 skill 只负责**生成成品图本身**，不做后处理。

## 什么时候进来

- 要一张带准确文字的图：任意领域的说明图、信息图、海报、插画题图、UI 示意
- 要写 MOSS-Image 长提示词或 JSON Layout 提示词
- 要扫多个 seed，挑一张文字与箭头最正确的图

## 不要在这里做的事

- 去背／像素化／调色盘量化 → `moss-image-asset-skill`
- 需要逐字精确、可编辑的矢量图 → Mermaid／Excalidraw／代码画图；生图只做示意
- 提示词里写 `transparent background`（模型会画棋盘格）

## 两条路线

| 路线 | 何时用 | 输入 | 优点 | 短板 |
|---|---|---|---|---|
| 散文 caption | 要视觉自然、箭头语义正确 | `--prompt prose.txt` | 图标／箭头更自然 | 位置靠描述，复现性弱 |
| JSON Layout | 文字位置必须精确、要可编辑复用 | `--draft draft.json` | 文字与元素位置精准，草稿可改框重跑 | 箭头方向不可靠，需扫 seed |

不确定时先用散文；要重排／改字／对齐网格再用 Layout。

**复杂表格 / 图标 / 多文字块混排 → 直接用 JSON Layout，不要用散文。** 散文对密集小字极易写错（实测 `62.6 GiB` 被写成 `32.6/82.6`）；改成逐元素 Layout（每个单元格一个 `text` 项、每个图标/面板一个 `object` 项）后，规格表可 3/3 全对。草稿写 `abs`/`xyxy` + `width/height`（本机 1936×1088），用 `run_diagram.py --draft` 自动编译出图。示例：`assets/layouts/spec_table_layout.json`（30 项规格表，3/3 全对）、`assets/layouts/multi_table_layout.json`（85 项：3 张表 + KPI + 行图标 + 环图，3/3 数据全对）。

## 快速开始

```bash
S=<skill>/scripts        # 例：.agents/skills/moss-image-diagram-skill/scripts
A=<skill>/assets

python3 $S/run_diagram.py --draft $A/layouts/<draft>.json \
  --outdir out --name arch --seed 101 --seeds 3
python3 $S/run_diagram.py --prompt <prose.txt> \
  --negative $A/negatives/hybrid.txt --outdir out --name fig --seeds 3
```

产出：`<name>_s<seed>.png`、`<name>_prompt.txt`、`<name>_negative.txt`；
Layout 路线额外产出 `<name>_draft.json`。`--dry-run` 只检查节点映射与提示词，不送任务。

## ComfyUI 地址配置

优先级：`--server` > 项目 `.env` 的 `COMFYUI_URL` > 内置默认值。
`.env` 查找：先 `--env-file`，再从当前目录向上找到第一个 `.env`（遇 `.git` 停止），最后 skill 根。
只读 `COMFYUI_URL` 一个键；地址非法会报错，不静默回退。启动时打印实际来源。

## 提示词护栏（实测有效，保留）

1. **描述成品图长什么样**，不要写「请帮我做一张…」；英文散文最稳。
2. **要显示的文字用引号原样写出**，保留大小写、标点与换行；换行用真实换行或 `\n`。
3. **详细远胜简短**：短提示词明显劣于详细提示词；JSON Layout 最稳。
4. **背景写死单一纯色** + `no checkerboard`；negative 加 `checkerboard, transparency pattern`。
5. negative **不要放泛化的 `text`**，放 `text gibberish, misspelled words, random letters`，否则会否掉要的标签。
6. 边长取 16 的倍数；草稿 `width/height` 必须匹配所选 workflow 的实际输出尺寸（见 `assets/workflows/`）。Step 参数用 workflow 默认即可，不必强加。
7. **指代必须消歧**：写清是哪个卡片／区域的哪条边，箭头尖端落到具体边缘。
8. **箭头长段不能删也不能拆**：删掉会让后面组件整块消失。
9. 中文标签与代码字符串用引号原样写；**长中文段落（>100 字）在引号内插真实换行**（每行 12–18 字）。
   竖版用 `assets/workflows/comfyui_25step_spectrum_portrait34.json`、宋体写 `traditional Chinese serif Songti`。

## 插画题图（领域无关，可选模板）

有数据的文章要一张「插画 + 数据卡」题图时，用 `assets/prompts/illustrated_data_card.txt`：
一个**可替换的脚手架**——占位符填文章主题与指标，配色只给建议值（暖纸底 + 深墨字 + 三色强调），
版式与领域都可变。任何领域都套：硬件、生物、历史、家电、软件。
默认**不加底部页脚带/署名条**，图片以内容收尾。
Read `references/illustration-style.md` for the palette suggestions and illustration method.

## 验收

先跑轻量门禁（`check_diagram.py` 需 Pillow，用 ComfyUI 的 python）：

```bash
python3 $S/check_diagram.py out/arch_s101.png
python3 $S/check_diagram.py out/arch_s101.png --ocr-prompt out/prompt.txt
```

`--ocr-prompt` 用 tesseract 校验引号内文字，默认只 WARN，`--strict` 才把缺字算失败。
浅底误判时加 `--skip-background`。再人工看：文字拼写、箭头方向、元素关系；
扫 3–4 个 seed 再挑（文字准确率高，箭头语义只有部分 seed 对）。

## 参考

Read these references as needed:

- Read `references/prompt-best-practices.md` for 官方规则与消融数据
- Read `references/layout-format.md` for 草稿／编译格式与坐标换算
- Read `references/negative-prompts.md` for negative 的实测差异
- Read `references/diagram-types.md` for 各类图的实测写法
- Read `references/illustration-style.md` for 插画×数据卡的配色建议与画法
- `references/case-study-prometheus.md` 与 `references/evaluation-and-iteration.md` 是实测记录，按需查

## Gotchas

- 官方短 negative 在浅底图上会画出棋盘格；默认用 `assets/negatives/hybrid.txt`。
- Layout 草稿是 `abs`/`xyxy` + `width/height`；编译后才是 `abs_centralized`/`yxyx`，不要手写中心坐标。
- 官方编译器输出单行 JSON；重新格式化后再贴回可能破坏解析。
- ComfyUI 模板的 `enable_prompt_enhancer` 会改写提示词并丢掉 layout；本机直连 `CLIPTextEncode`，无此问题。
- 箭头方向是 Layout 的短板，`summary.caption` 只能改善不能保证。
- 默认地址可在配置里改，由 `--server` 或 `.env` 覆盖；换机器不必改 skill。
- `.env` 不要放进 skill 目录（工厂审计判为 high）；只读项目根的 `.env`。
- `draw exactly one connector line` 之类约束收益很小；多余连线按人工修整。
- prompt + seed 只复现构图，不复现像素；严格复现要记录服务器地址与 ComfyUI 版本。
- OCR 对小字误判较多，默认 WARN，别当硬门禁用。
- 浅色背景会被背景检查误判，用 `--skip-background`；导出封面用 `magick <png> -filter Lanczos -resize 1200x675 -quality 95 cover.jpg`。
- **散文路线**的经验值：单张约 ≤6 个面板较稳（这不是建模限制）；7+ 面板（实测三栏+表格）会漏轴刻度、丢数据点、堆叠比例画错——**这只针对散文提示词**。**JSON Layout 不受此限**：实测 30 项规格表、85 项（3 张表 + KPI + 行图标 + 环图）都 3/3 数据全对。Layout 的真实约束是画布边长 16 的倍数、bbox 不越界、文字能放进框、生成更慢；**没有固定项数上限**。密集仪表盘文案模板见 `pix-bbs-tech-article-skill/assets/prompts/dense_dashboard.txt`。

---
name: moss-image-diagram-skill
description: >-
  用 MOSS-Image 生成文字准确、版面可控的技术图／架构图／信息图／海报；支持英文散文提示词与 JSON Layout（abs/xyxy 草稿编译为 abs_centralized/yxyx），本机 ComfyUI 出图并保存图片＋提示词＋可编辑草稿。Triggers: 架构图, 技术图, 信息图, 流程图, 海报, MOSS-Image 提示词, layout 提示词, 文字渲染, diagram, infographic, architecture diagram.
license: MIT
author: pix
activation: /moss-image-diagram-skill
metadata:
  author: pix
  version: 0.2.0
  created: 2026-11-27
  last_reviewed: 2026-11-27
  review_interval_days: 90
  dependencies:
    - url: http://192.168.1.8:8188
      description: 本机 ComfyUI 服务；可由项目 .env 的 COMFYUI_URL 覆盖
  schema_expectations:
    - url: http://192.168.1.8:8188
      description: ComfyUI API /prompt, /history/{id}, /view, /system_stats
  permissions:
    network:
      - 192.168.1.8:8188
provenance:
  maintainer: pix
  version: 0.2.0
  created: 2026-11-27
  source_references:
    - https://github.com/OpenMOSS/MOSS-Image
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

# 散文路线：先把已验证的模板复制到项目再改
cp $A/prompts/prometheus_architecture.txt prometheus/prompt.txt
python3 $S/run_diagram.py \
  --prompt prometheus/prompt.txt \
  --negative $A/negatives/hybrid.txt \
  --outdir prometheus --name arch_prose --seed 201 --seeds 3
```

产出：`<name>_s<seed>.png`、`<name>_prompt.txt`、`<name>_negative.txt`；
Layout 路线额外产出 `<name>_draft.json`。`--dry-run` 只检查节点映射与提示词，不送任务。

## ComfyUI 地址配置

优先级：`--server` 显式参数 > 项目 `.env` 的 `COMFYUI_URL` > 默认 `http://192.168.1.8:8188`。

```dotenv
# 项目根目录 .env
COMFYUI_URL=http://192.168.1.8:8188
```

- `.env` 查找：先 `--env-file`，再从当前目录向上找到第一个 `.env`（遇 `.git` 停止），
  最后才是 skill 所属项目根。`.env` 存在但没写 `COMFYUI_URL` 时走默认。
- 只读取 `COMFYUI_URL` 这一个键，支持 `export `、引号与行尾注释；不执行文件、不展开变量。
- 地址非法（不是 `http(s)://host[:port]`）会直接报错，不静默回退。
- 启动时打印 `[comfy] server=... (from cli|env:...|default)`，据此确认实际地址。

## 提示词规则

1. **描述成品图长什么样**，不要写「请帮我做一张…」；英文散文最稳。
2. **要显示的文字用引号原样写出**，保留大小写、标点与换行；换行用真实换行或 `\n` 自己控制。
3. **详细远胜简短**：官方消融 short 1081.70、detailed 1509.21、直接扩写 1541.45、**JSON Layout 1622.87 Elo**。
4. **背景写死单一纯色** + `no checkerboard`；negative 里加 `checkerboard, transparency pattern`。
5. negative **不要放泛化的 `text`**，改放 `text gibberish, misspelled words, random letters`，否则会否掉要的标签。
6. 尺寸边长须为 16 的倍数；本机工作流出图 1936×1088，草稿的 `width/height` 必须与之一致。
7. 本机 25 步 / CFG 2.5 / `er_sde` + Spectrum 加速；长提示词足够，不必加到 50 步。
8. **指代必须消歧**：不要写「右边的白卡」；写「琥珀色卡片正下方的右下白卡」，
   并把箭头尖端落到具体边缘（如 `arrowhead touching the top edge of the orange container`）。
9. **箭头长段不能删也不能拆**：删掉后右侧组件整块消失，拆成 `X points into Y` 短句会漏掉靠后元素。
10. 中文标签与 `up{job="api"}` 这类代码字符串用引号原样写即可（实测 4/4 正确）；
    **长中文段落（>100 字）必须在引号内插真实换行**（每行 12–18 字），否则会渲染成乱码
    （174 字不拆行 3/3 乱码，拆行后 2/2 正确）。竖版图卡用 `assets/workflows/comfyui_25step_spectrum_portrait34.json`
    （3:4）、宋体写 `traditional Chinese serif Songti`，模板 `assets/prompts/chinese_poster_serif.txt`。

## Illustrated data-card（领域无关的插画题图）

有数据的文章要一张「插画 + 数据卡」题图时，用 `assets/prompts/illustrated_data_card.txt`：
领域无关模板，只描述配色与画法——暖纸底、深墨字、三色强调（绿=主/输入、橙=次/输出、琥珀=补充），
左侧画文章主题的一个具体物件/场景，右侧放两张指标卡。把 `[SUBJECT]` 等占位换成任意领域的主体即可
（显卡、显微镜、桥、咖啡机……），不要把它用成只会画计算机。
Read `references/illustration-style.md` for the full palette suggestions and illustration method.

## 验收

先跑轻量门禁（需 Pillow，用 ComfyUI 的 python）：

```bash
python3 .agents/skills/moss-image-diagram-skill/scripts/check_diagram.py prometheus/arch_s101.png
python3 .agents/skills/moss-image-diagram-skill/scripts/check_diagram.py prometheus/arch_s101.png \
  --ocr-prompt prometheus/prompt.txt
```

`--ocr-prompt` 用 tesseract 校验引号内文字（需 `~/.local/share/tessdata` 的 `eng+chi_sim`），
默认只 WARN；`--strict` 才把缺字算失败。渐变封面加 `--skip-background`。

再人工检查：

- 图片能打开、尺寸为 1936×1088，背景单一纯色、无棋盘格。
- 引号内文字拼写全部正确（人工看，模型偶尔把 `HTTP` 拼成 `HTTG`）。
- 箭头方向与元素关系符合意图（人工看）。
- 扫 3–4 个 seed 再挑：文字准确率高，但箭头语义只有部分 seed 正确；8 个也不保证零瑕疵。

## 参考

Read these references as needed:

- Read `references/prompt-best-practices.md` for 官方规则与消融数据
- Read `references/layout-format.md` for 草稿／编译格式、坐标换算、常见错误
- Read `references/negative-prompts.md` for 三种 negative 的实测差异
- Read `references/case-study-prometheus.md` for Prometheus 架构图的完整实验记录
- Read `references/evaluation-and-iteration.md` for 箭头措辞、指代消歧、文字压力与跨机复现结论
- Read `references/diagram-types.md` for 时序图／甘特图／图卡／流程图／分层架构图的实测写法
- Read `references/illustration-style.md` for 领域无关的插画×数据卡配色建议与画法

## Gotchas

- 官方短 negative 在浅底图上会画出棋盘格背景；本 skill 默认用 `assets/negatives/hybrid.txt`。
- Layout 草稿是 `abs`/`xyxy` + `width/height`；编译后才是 `abs_centralized`/`yxyx`，**不要手写中心坐标**。
- 官方编译器输出单行 JSON；重新格式化后再贴回可能破坏解析。
- ComfyUI 模板的 `enable_prompt_enhancer` 会改写提示词并丢掉 layout；本机直连 `CLIPTextEncode`，无此问题。
- 箭头方向是 Layout 的短板：`summary.caption` 里描述箭头只能改善，不能保证。
- 默认地址是 `192.168.1.8:8188`，不是 `127.0.0.1`；旧机器若只在本地跑 ComfyUI，要显式传 `--server` 或写 `.env`。
- `.env` 不要放进 skill 目录（工厂审计会把嵌套 `.env` 判为 high）；只读项目根的 `.env`。
- 加 `draw exactly one connector line` / `no duplicate arrows` 约束收益很小；多余连线按人工修整处理。
- prompt + seed 只复现构图，不复现像素；严格复现要记录服务器地址与 ComfyUI 版本。
- OCR 对小字误判较多（实测架构图 14 个标签只命中 9 个）；默认 WARN，别当硬门禁用。
- 浅色/米色背景会被 `check_diagram.py` 的纯色背景检查误判；加 `--skip-background` 跳过，文字仍要人工核对。
- MOSS 出图是 1936×1088；要当 16:9 封面用 `magick <png> -filter Lanczos -resize 1200x675 -quality 95 cover.jpg` 转，别直接拉伸。

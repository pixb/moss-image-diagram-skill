---
name: moss-image-diagram-skill
description: >-
  Generate finished diagrams and infographics with accurate text and controlled layout using MOSS-Image on a local ComfyUI: architecture diagrams, flowcharts, posters, illustrated data cards, UI mockups, comparison charts, and cartoon gradient-outline tech thumbnails with brush-stroke banners and glossy outlined lettering. Also imitates an existing cover image from a written description. Supports English prose captions and JSON Layout (editable abs/xyxy drafts compiled to abs_centralized/yxyx), sweeps seeds, and saves PNG plus prompt/negative/draft. Triggers: diagram, infographic, architecture diagram, flowchart, poster, illustration, thumbnail, cover, cartoon, cartoon cover, tech cover, glossy gradient lettering, brush-stroke banner, flat vector, dark green, dark-green infographic, causal infographic, technical illustration, machine illustration, lab equipment, control panel, robotic arm, MOSS-Image, layout prompt, text rendering, 架构图, 信息图, 流程图, 流程信息图, 海报, 插画, 封面, 缩略图, 卡通, 卡通封面, 科技封面, 渐变描边字, 扁平, 墨绿, 墨绿信息图, 技术插画, 设备插画, 实验室插画, 控制面板, 机械臂, 复刻插画, layout 提示词.
license: MIT
author: pix
activation: /moss-image-diagram-skill
metadata:
  author: pix
  version: 0.4.3
  created: 2026-11-27
  last_reviewed: 2026-12-10
  review_interval_days: 90
  dependencies:
    - url: http://127.0.0.1:8188
      description: Default local ComfyUI address; override with COMFYUI_URL in the project .env or with --server. No skill edit needed when moving machines.
  schema_expectations:
    - url: http://127.0.0.1:8188
      description: ComfyUI API /prompt, /history/{id}, /view, /system_stats
  permissions:
    network:
      - 127.0.0.1:8188
provenance:
  maintainer: pix
  version: 0.4.3
  created: 2026-11-27
  source_references:
    - https://github.com/OpenMOSS/MOSS-Image
---

# /moss-image-diagram-skill

Generate **finished images with accurate text and a controlled layout** using MOSS-Image: architecture diagrams, infographics, posters, illustrated title cards, and UI mockups.
Division of labour: `moss-image-asset-skill` turns PNGs into pixel assets (background removal, downsampling, quantization); this skill only **generates the finished image** and does no post-processing.

## When to use

- You need a diagram with accurate text: explanation graphics, infographics, posters, illustrated title cards, UI mockups in any domain
- You want to imitate an existing image (e.g. a video thumbnail) by describing its layout, text and style in prose
- You need a long MOSS-Image prompt or a JSON Layout prompt
- You want to sweep seeds and pick the image with the most correct text and arrows

## Do not use it for

- Background removal, pixelation, palette quantization → `moss-image-asset-skill`
- Literally exact, editable vector art → Mermaid / Excalidraw / code; generated images are illustrations only
- `transparent background` in a prompt (the model draws a checkerboard)

## Two routes

| Route | When | Input | Strength | Weakness |
|---|---|---|---|---|
| Prose caption | Natural visuals, correct arrow semantics | `--prompt prose.txt` | Icons and arrows look more natural | Position relies on description; weaker reproducibility |
| JSON Layout | Text positions must be exact and reusable | `--draft draft.json` | Exact text/element positions; editable draft can be rerun | Arrow direction unreliable; seed sweep needed |

When unsure, start with prose; switch to Layout for reflow, text edits, or grid alignment.

**Few text blocks with large display type → prose is reliable too.** A stylized thumbnail with 4 short labels (English headline + Chinese banner + two Latin pills) rendered all 4 labels correctly on 6/6 seeds across two sweeps; glossy gradients, outlines and brush strokes are easier to describe than to pin with Layout. The "dense small text" rule below applies to many small cells, not to a handful of big headings.

**Measured nuance:** prose can render many short uppercase labels correctly (12/12 on a dense dark-green infographic) yet still lose spatial fidelity — an icon became oversized, a ribbon banner moved, an edge element was cropped. The reason to prefer Layout for dense figures is **placement and proportion**, not only text accuracy.

**Dense tables / icons / multiple text blocks → use JSON Layout, not prose.** Prose reliably miswrites dense small text (measured `62.6 GiB` rendered as `32.6/82.6`). With per-element Layout (one `text` item per cell, one `object` item per icon/panel) a spec table reached 3/3 exact. Write the draft in `abs`/`xyxy` with `width`/`height` (the bundled workflow outputs 1936×1088); `run_diagram.py --draft` compiles and renders it. Examples: `assets/layouts/spec_table_layout.json` (30-item spec table, 3/3) and `assets/layouts/multi_table_layout.json` (85 items: three tables + KPIs + row icons + donut, 3/3).

## Small icons by default

Every finished figure should carry 1–3 small flat-vector icons as visual anchors: one on the cover/illustration, one per KPI tile, and up to three on chart panels. Icons are decoration only — no letters, no digits, no brand logo inside them; keep them out of dense spec tables and away from numeric axes. In a prose prompt, name each icon and where it sits; in a JSON Layout draft, give each icon its own `object` item with a `caption` describing its shape and position, not just a mention in `summary`. During a seed sweep, reject a seed that drops an icon just as you would one that corrupts a digit.

## Quick start

```bash
S=<skill>/scripts        # e.g. .agents/skills/moss-image-diagram-skill/scripts
A=<skill>/assets

python3 $S/run_diagram.py --draft $A/layouts/<draft>.json \
  --outdir out --name arch --seed 101 --seeds 3
python3 $S/run_diagram.py --prompt <prose.txt> \
  --negative $A/negatives/hybrid.txt --outdir out --name fig --seeds 3
```

Outputs: `<name>_s<seed>.png`, `<name>_prompt.txt`, `<name>_negative.txt`; the Layout route also writes `<name>_draft.json`. `--dry-run` checks node mapping and prompts without submitting a job.

## ComfyUI address

Priority: `--server` > `COMFYUI_URL` in the project `.env` > built-in default.
`.env` lookup: `--env-file` first, then the first `.env` found walking up from the current directory (stopping at `.git`), then the skill root.
Only the `COMFYUI_URL` key is read; an invalid address is an error, never a silent fallback. The effective source is printed at startup.

## Prompt guardrails (measured, keep them)

1. **Describe what the finished image looks like**, not "please make me..."; English prose is the most reliable.
2. **Write visible text verbatim inside quotes**, preserving case, punctuation, and line breaks; use real newlines or `\n`.
3. **Detailed beats short**: short prompts are clearly worse; JSON Layout is the most reliable.
4. **Pin the background to one solid colour** plus `no checkerboard`; add `checkerboard, transparency pattern` to the negative.
5. **Do not put generic `text` in the negative**; use `text gibberish, misspelled words, random letters`, otherwise required labels get rejected.
6. Side lengths must be multiples of 16; draft `width`/`height` must match the chosen workflow's real output size (see `assets/workflows/`). Leave step parameters at workflow defaults.
7. **Disambiguate references**: say which card or region and which edge; put arrowheads on a specific edge.
8. **Never delete or split a long arrow clause**: removing it makes later components disappear wholesale.
9. Write Chinese labels and code strings verbatim in quotes; for **long Chinese passages (>100 characters) insert real line breaks inside the quotes** (12–18 characters per line).
   For portrait images use `assets/workflows/comfyui_25step_spectrum_portrait34.json` and specify `traditional Chinese serif Songti`.

## Illustrated title cards (domain-agnostic optional template)

For a data-driven article needing an "illustration + data card" title image, use `assets/prompts/illustrated_data_card.txt`: a **replaceable scaffold** — fill the slots with the article's subject and metrics; the palette values are suggestions only (warm paper + dark ink + three accents). Layout and domain are both swappable: hardware, biology, history, appliances, software.
No bottom footer or credit band by default; the image ends with its content.
Read `references/illustration-style.md` for palette suggestions and illustration method.

## Cartoon gradient-outline thumbnails

For a video-cover or click-through thumbnail — big gradient headline, brush-stroke banner, gradient pill badges, 1–2 product objects at the top, decorative stars/sparks — use `assets/prompts/stylized_thumbnail.txt`: a **replaceable scaffold** with bracketed slots for background, icons, headline, banner, pills and palette. Verified 6/6 seeds correct on all 4 labels including Chinese.

When imitating a reference image, first describe it spatially in the prompt's order (background → top objects → headline → banner → bottom badges → decorations), quote every visible string verbatim, then sweep 3 seeds and pick on composition. Use `--skip-background` with `check_diagram.py` for patterned/wavy backgrounds. Export covers with `magick <png> -filter Lanczos -resize 1200x675 -quality 95 cover.jpg`.

## Flat-vector technical illustrations

For machine / lab / control-panel illustrations — central equipment, robotic arms, lab-coated figures, a foreground console with small captions — use `assets/prompts/flat_tech_illustration.txt` and the 38-item example `assets/layouts/lab_equipment_layout.json` (9 text + 29 object items, verified 9/9 labels in 3/3 seeds). Scale the reference boxes into the 1936×1088 workflow canvas, keep one `text` item per label and one `object` item per mechanical part, and sweep 3 seeds. Prose keeps the labels but drifts on proportions; Layout keeps both.

## Acceptance

Run the lightweight gate first (`check_diagram.py` needs Pillow; install it in the interpreter you use):

```bash
python3 $S/check_diagram.py out/arch_s101.png
python3 $S/check_diagram.py out/arch_s101.png --ocr-prompt out/prompt.txt
```

`--ocr-prompt` uses tesseract to check quoted strings; by default it only WARNs, `--strict` makes missing text a failure. If tesseract is not installed the OCR step is skipped with a WARN and does not fail the gate; install tesseract plus `chi_sim` traineddata to enable Chinese label checks. Add `--skip-background` for light-background false positives. Then inspect manually: spelling, arrow direction, element relationships; sweep 3–4 seeds before picking (text accuracy is high; arrow semantics only work in some seeds).

## References

Read these as needed:

- Read `references/prompt-best-practices.md` for official rules and ablation data
- Read `references/layout-format.md` for the draft/compiled formats and coordinate conversion
- Read `references/negative-prompts.md` for measured differences between negative prompts
- Read `references/diagram-types.md` for tested prompt skeletons by diagram type
- Read `references/illustration-style.md` for illustration × data-card palette and method
- `references/case-study-prometheus.md` and `references/evaluation-and-iteration.md` are experiment records; consult on demand
- Read `references/multi-panel-charts.md` before building any multi-chart dashboard: verified rules for item grouping, appearance-only captions, `with no other text`, 4-row/2-or-4-column panels, and splitting multi-series lines into single-series panels (3/3 stable single-generation dashboards)

## Gotchas

- The official short negative draws checkerboards on light backgrounds; default to `assets/negatives/hybrid.txt`.
- Drafts use `abs`/`xyxy` + `width`/`height`; only compiled prompts use `abs_centralized`/`yxyx`. Never hand-write centre coordinates.
- The official compiler emits single-line JSON; reformatting before pasting back can break parsing.
- ComfyUI templates may enable `enable_prompt_enhancer`, rewriting prompts and dropping layout; the bundled workflows connect `CLIPTextEncode` directly.
- Arrow direction is Layout's weak point; `summary.caption` improves but does not guarantee it.
- Read `scripts/config.py` to see the default address; run with `--server` or `.env` to override it; moving machines needs no skill edit.
- Do not place a `.env` inside the skill directory (audits flag it as high); only read the project-root `.env`.
- Constraints such as `draw exactly one connector line` add little; trim extra connectors by hand.
- prompt + seed reproduce composition, not pixels; strict reproduction needs the server address and ComfyUI version.
- OCR misreads small text; keep it as a warning, not a hard gate.
- Without tesseract, `--ocr-prompt` prints `OCR SKIPPED` and passes; that is not text verification — inspect manually or install tesseract + `chi_sim` traineddata.
- Light backgrounds trip the background check; use `--skip-background`. Export covers with `magick <png> -filter Lanczos -resize 1200x675 -quality 95 cover.jpg`.
- **Prose route** empirical limit: about ≤6 panels per image is stable (not a model limit); 7+ panels (e.g. three columns plus a table) lose axis ticks, data points, and stack proportions. **JSON Layout has no such limit**: a 30-item spec table and an 85-item dashboard (3 tables + KPIs + row icons + donut) were 3/3 correct. Layout's real constraints are multiples-of-16 canvas edges, in-bounds boxes, text fitting its box, and slower generation.

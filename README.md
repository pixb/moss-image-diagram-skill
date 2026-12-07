# moss-image-diagram-skill

![License: MIT](https://img.shields.io/badge/license-MIT-green.svg?style=flat-square)
![Python](https://img.shields.io/badge/python-%3E%3D3.10-blue.svg?style=flat-square)
![Backend](https://img.shields.io/badge/backend-ComfyUI-005F73.svg?style=flat-square)
![Model](https://img.shields.io/badge/model-MOSS--Image-427B58.svg?style=flat-square)
![Routes](https://img.shields.io/badge/routes-prose%20%2B%20JSON%20Layout-427B58.svg?style=flat-square)

Generate finished technical diagrams, architecture diagrams and infographics with accurate text and controlled layout using MOSS-Image. Saves the PNG together with its prompt, negative prompt and editable Layout draft.
Division of labour: `moss-image-asset-skill` handles pixel-asset post-processing; this skill generates finished images.

## Examples

All images below were generated locally with this skill and the bundled ComfyUI workflow.

### Prose route — pipeline diagram

![Prose route example: five-stage local image pipeline](assets/examples/pipeline.jpg)

Prose keeps icons and arrow semantics natural. Quote every visible label and point arrowheads at a named edge; keep the long arrow clause intact.

### Prose route — illustrated data card cover

![Illustrated cover example: laptop illustration with two data cards](assets/examples/cover.jpg)

Fill `assets/prompts/illustrated_data_card.txt` with one concrete subject and two metrics. Sweep seeds until every quoted number is correct.

### Route comparison figure

![Route comparison: prose caption versus JSON Layout](assets/examples/route-comparison.jpg)

Prose may corrupt dense small text (the crossed-out `32.6 GiB`); JSON Layout places each cell in its own box and rendered `62.6 GiB` correctly in all three seeds.

### JSON Layout route — 85-item multi-table dashboard

![JSON Layout example: three tables, KPI row, row icons and a donut chart](assets/examples/layout-dashboard.jpg)

One `text` item per cell, one `object` item per icon; draft in `abs`/`xyxy`, compile to `abs_centralized`/`yxyx`. See `assets/layouts/multi_table_layout.json`.

## Install

```bash
git clone https://github.com/pixb/moss-image-diagram-skill.git \
  .agents/skills/moss-image-diagram-skill
```

Or as a submodule of an existing project:

```bash
git submodule add https://github.com/pixb/moss-image-diagram-skill.git \
  .agents/skills/moss-image-diagram-skill
```

## Requirements

- A ComfyUI server with MOSS-Image-SFT, Qwen3.5-9B (type `moss_image`) and Flux2-VAE loaded. Default address: `http://127.0.0.1:8188`.
  Override with `COMFYUI_URL=http://host:8188` in the project-root `.env`; an explicit `--server` wins over both.
- Bundled workflow: `assets/workflows/comfyui_25step_spectrum.json` (25 steps / CFG 2.5 / er_sde / Spectrum acceleration).
- Python 3.10+; the generation path uses only the standard library. `compile_prompt.py` comes from the official OpenMOSS prompt-enhancer.
  `check_diagram.py` needs Pillow; run it with an interpreter that has Pillow installed.
  `--ocr-prompt` additionally needs tesseract with `eng+chi_sim` training data (for example in `~/.local/share/tessdata`).

## Usage

See `SKILL.md`. Most common:

```bash
S=.agents/skills/moss-image-diagram-skill/scripts
A=.agents/skills/moss-image-diagram-skill/assets

python3 $S/run_diagram.py --draft $A/layouts/prometheus_layout_draft.json \
  --outdir out --name arch --seed 101 --seeds 3

python3 $S/run_diagram.py --prompt out/prose.txt \
  --outdir out --name arch_prose --seed 201 --seeds 3
```

## Upstream projects

- [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image) — the OpenMOSS image model and official prompt-enhancer / Layout specification used by this skill.
- [ComfyUI](https://github.com/Comfy-Org/ComfyUI) — the local generation backend; this skill submits API-format workflows to it.

## Layout

```
scripts/
  run_diagram.py       one command: compile prompt -> generate -> save outputs
  compile_prompt.py    official Layout compiler (draft -> model prompt)
  comfy_run.py         ComfyUI submit / poll / download
  config.py            ComfyUI address resolution (--server > .env > default)
  check_diagram.py     lightweight gate: size / solid background (needs Pillow)
  tests/               address-resolution unit tests
assets/
  workflows/           25-step Spectrum workflows (landscape + portrait)
  layouts/             Prometheus Layout draft example
  prompts/             verified templates: architecture / sequence / Gantt / cards / flowcharts
  negatives/           official.txt / hybrid.txt
  examples/            README example images
references/            prompt rules, Layout format, negative tests, case study and iteration notes
```

## License

MIT

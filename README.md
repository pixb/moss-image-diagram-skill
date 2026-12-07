# moss-image-diagram-skill

Generate finished technical diagrams, architecture diagrams and infographics with accurate text and controlled layout using MOSS-Image. Saves the PNG together with its prompt, negative prompt and editable Layout draft.
Division of labour: `moss-image-asset-skill` handles pixel-asset post-processing; this skill generates finished images.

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
references/            prompt rules, Layout format, negative tests, case study and iteration notes
```

## License

MIT

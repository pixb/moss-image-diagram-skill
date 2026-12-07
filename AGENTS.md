# AGENTS.md — moss-image-diagram-skill

Agent-facing summary. See `SKILL.md` for the full instructions.

## When to use

- Generate diagrams with accurate text via MOSS-Image: explanation graphics, infographics, posters, illustrated title cards, UI mockups
- Write long MOSS-Image prompts, or compile an editable Layout draft into a model prompt
- Submit an existing prompt/draft to a local ComfyUI and save the image plus its prompt

## Do not use it for

- Background removal, pixelation, palette quantization → `moss-image-asset-skill`
- Literally exact editable vector art → Mermaid / Excalidraw / code
- `transparent background` in a prompt

## Common commands

```bash
S=<skill>/scripts
A=<skill>/assets
python3 $S/run_diagram.py --draft $A/layouts/<draft>.json --outdir out --name <name> --seeds 3
python3 $S/run_diagram.py --prompt <prose.txt> --outdir out --name <name> --seeds 3
```

One command does: compile/copy prompt → submit via `comfy_run.py` → download PNG → save prompt/negative/draft copies.
Run `--dry-run` first to confirm node mapping, then generate for real.

## Decision rule

- Natural look and correct arrow semantics → prose route
- Exact text positions and editable reuse → Layout route
- Sweep multiple seeds on both routes before picking.

## Gotchas

- Default to `assets/negatives/hybrid.txt`; the official short negative produces checkerboards on light backgrounds.
- Drafts use `abs`/`xyxy` + `width`/`height` (multiples of 16, matching the chosen workflow); the compiler emits `abs_centralized`/`yxyx`.
- Never fully trust arrow direction from Layout; inspect it manually.
- Bundled workflows connect `CLIPTextEncode` directly; do not enable a prompt enhancer that rewrites layout.
- Address priority: `--server` > project `.env` `COMFYUI_URL` > default in `scripts/config.py`; the effective source is printed.
- Light backgrounds trip the background check; use `--skip-background`. Export covers with Lanczos scaling, never a direct stretch.

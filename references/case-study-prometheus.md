# Case study: Prometheus architecture diagram

This file keeps only conclusions that an agent can reuse. The full experiment notes are not part of this skill package.

## Experiment matrix

| Run | Positive | Negative | Result |
|---|---|---|---|
| A: prose (seeds 101–105) | Prose, components and arrows described left → centre → top → right → bottom, labels quoted, palette locked | Long version (excludes checkerboard and misspellings) | 5/5 usable, clean background, correct text; best arrow semantics; seed 102 was best |
| B: prose + official short negative (203–204) | Same as A | `official.txt` | Both produced checkerboard backgrounds |
| C: Layout v1 (201–202) | Official compiler output | `official.txt` | Exact text positions, clean background; seed 201 rendered `HTTP` as `HTTG`; too much empty space under containers |
| D: Layout v2 (301–303) | Tighter boxes plus arrow description in `summary.caption` | `hybrid.txt` | Text 3/3 correct, tight layout, arrows with arrowheads; alert arrows became bidirectional and extra lines appeared from the chip to Grafana |

## Conclusions

- Natural look and correct arrow semantics → prose route, best result `architecture.png`.
- Exact text positions and editable reuse → Layout route, best result `architecture_layout.png`; see `assets/layouts/prometheus_layout_draft.json`.
- Sweep 3–5 seeds on both routes: text accuracy is high, but arrow direction and icon semantics are only correct in some seeds.

## Reproduction

```bash
S=.agents/skills/moss-image-diagram-skill/scripts
A=.agents/skills/moss-image-diagram-skill/assets

python3 $S/run_diagram.py --draft $A/layouts/prometheus_layout_draft.json \
  --outdir out --name arch --seed 301 --seeds 3

python3 $S/run_diagram.py --prompt out/prose.txt \
  --outdir out --name arch_prose --seed 101 --seeds 5
```

## Model setup used in the experiment

MOSS-Image-SFT `moss_image_sft_int8_convrot.safetensors` + `qwen3.5_9b_int8_convrot.safetensors`
(type `moss_image`) + `flux2-vae_small.safetensors`; SpectrumMOSS 25 steps, CFG 2.5,
`er_sde`/`simple`, 1936×1088 (16:9, 2MP).

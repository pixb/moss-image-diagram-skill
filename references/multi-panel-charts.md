# Multi-panel chart dashboards: empirically verified rules (2026-12)

Experiments on the bundled 1936x1088 / 25-step workflow. Each rule below was
measured across 2-3 seeds; "n/n" means fully correct seeds out of seeds tried.

## Stable recipe for a many-chart single generation

A figure with horizontal bars, vertical bars, two line charts, a donut, a
compact table and four KPIs (111 layout items) rendered **3/3 fully correct**
with all rules below applied. Final artifact: `figs/chartlab_split_final.jpg`.

## Rules

1. **Group items by panel; inside each panel emit objects before text.**
   Global "all objects, then all texts" ordering (49 objects + 66 texts) split a
   line panel's markers from its value labels and was unstable. Per-panel
   locality with objects-first was the decisive structural fix.
   Order panels in reading order: header, top row left→right, bottom row left→right.

2. **Captions describe appearance only — never position.**
   Remove phrases such as `above the bar`, `at the right end of the bar`,
   `below the axis`, `in the donut centre`, `connecting the lower-left marker to
   the upper-right marker`. Positions belong exclusively in `bbox`; duplicating
   them in `caption` makes MOSS reassign labels to the wrong elements.
   Example: `Dark green monospace text.` + bbox, not `the green value label above
   the green marker`.
   Before/after (multi-series line in a dense dashboard): **0/3 → 3/3** once
   positional caption words were removed and grouping was applied.

3. **End `summary.caption` with `with no other text`.**
   Suppresses stray labels (observed: spurious `2.82 s`, `39.8%` in a legend).
   Keep `text gibberish, misspelled words, random letters` in the negative;
   never add generic `text` to the negative (it rejects wanted labels).

4. **Split multi-series line charts into one-series-per-panel charts.**
   A 2-series line panel (4 markers + 2 polylines + 4 labels) inside a dense
   dashboard stayed at 0/3 — line segments were simplified and markers merged.
   Splitting it into two small panels, each with exactly one series (2 markers,
   1 polyline, 2 labels), produced **3/3 correct** single-generation dashboards.
   A standalone 2-series line chart with rule 2 applied is also 3/3 correct.

5. **Keep every panel at 4 rows; use 2 or 4 columns.**
   MOSS enforces a uniform 4-row rhythm across panels and invents rows where
   fewer were specified (3-row and 2-row panels got phantom/duplicated rows).
   Pad tables with honest derived/summary rows (e.g. a `GAP` row) to reach 4.
   A 3-column panel lost its third column in 2/3 seeds; 2-column and 4-column
   panels were stable.

6. **Draft `width`/`height` MUST equal the workflow output size (1936x1088).**
   A 928x416 draft was compiled to centred coordinates and rendered as a small
   shrink-wrapped cluster in the middle of the 1936x1088 canvas. Generate at
   full size, then crop/resize with ImageMagick when a smaller panel is needed.

7. **Inference settings: the bundled 25-step / CFG 2.5 / er_sde workflow is
   sufficient.** A 50-step / CFG 3 / Euler workflow gave equal digit accuracy
   on the corrected line chart, with occasional faint vertical banding. Prefer
   the fast workflow and sweep 3 seeds.

8. **Add three decorative structure objects copied from a cloud-model dashboard.**
   Tested by restyling the 138-item `chart8_layout.json` into a 157-item enhanced
   draft (`assets/layouts/chart8_enhanced_layout.json`); seed 1502 kept every digit
   correct while all three details rendered cleanly. These are cheap, low-risk
   objects because they describe appearance only and sit behind/inside existing
   shapes:
   - **Panel border**: change the panel caption from `A light cream rounded panel`
     to `A light cream rounded panel with a thin dark charcoal border`. Gives the
     grid a crisp outline without shifting any text.
   - **KPI card frame**: add one `object` item per KPI tile —
     `A light cream rounded card with a thin dark charcoal border` with a bbox
     wrapping the tile's icon + text. Emit it BEFORE the tile's icon and text
     (objects-first grouping, rule 1).
   - **Bar highlight line**: add one `object` item inside every bar —
     `A thin cream highlight line inside the bar`. For horizontal bars place a
     slim horizontal strip near the top edge; for vertical bars a slim vertical
     strip near the left edge. Clamp short bars: `x2 = max(end, x1 + 6)` so the
     bbox never collapses to zero width (llama.cpp / 1172 did on first attempt).

9. **Donut: caption it as a closed ring, and drop the `lookups` label.**
   `A ... donut ring with one small tan gap` makes MOSS punch a visible hole in
   the ring on every seed. Caption it `A fully closed donut ring, <colour> with a
   small <neutral> segment` instead; the hit/miss split still reads correctly.
   Also remove the redundant `lookups` text item under the donut: it was the
   single biggest source of ghost labels (`lookups lookups`, `lA0I/7T0`, random
   numbers) across all 12 light/dark variants. Dropping it made 12/12 variants
   clean. Keep only the centre number and the fraction line.

## Capability summary (measured)

| Element | Method | Correctness |
| --- | --- | --- |
| Horizontal / vertical bar charts | JSON Layout | 3/3, exact values and proportional bars |
| Donut + centre number | JSON Layout | 3/3 |
| Compact tables / KPI tiles | JSON Layout | 3/3 when 4 rows, 2 or 4 columns |
| Single-series line chart (standalone) | JSON Layout | 3/3 after rule 2 |
| Two-series line chart (standalone) | JSON Layout | 3/3 after rule 2 |
| Two-series line inside dense dashboard | JSON Layout | 0/3; split into single-series panels |
| Line chart (prose route) | prose | labels often right, series lines unreliable |

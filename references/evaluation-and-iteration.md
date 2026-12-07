# Evaluation and iteration (measured conclusions)

Source: 24 comparison renders from the original experiment notes (20 arrow ablation, 8 overdraw, 4 text stress, 1 cross-machine). Conclusions are ordered by impact on prompt writing.

## 1. Arrow wording

| Wording | Correct target arrows | Complete content | Conclusion |
|---|---|---|---|
| One long clause describing arrows together with components (A/E) | 6.9/8 → 7.5/8 | 8/8 | **Best**; keep it |
| Only `arrows connect the boxes` (B) | 2.0/8 | 0/4 | Right-side components disappeared entirely |
| Split into short `X points into Y` sentences (C) | 4.0/8 | 0/4 | Later GRAFANA / REMOTE STORAGE elements were lost |
| JSON Layout (D) | 4.0/8 | 4/4 | Exact positions, weaker relationships |

**That long clause doubles as the content checklist; do not delete or split it.**

## 2. References must be disambiguated

- Vague: `a white card on the right containing "GRAFANA / API"` → 8/8 connected GRAFANA to Alertmanager wrongly or left it dangling.
- Rewritten: `the lower-right white card directly below the amber card, containing "GRAFANA / API"` → wrong connections dropped to 1/4.
- Vague: `from SERVICE DISCOVERY down into RETRIEVAL` → 2/8 arrows reversed.
- Rewritten: `from SERVICE DISCOVERY downward, with the arrowhead touching the top edge of the orange container` → 0/4 reversed.

Rule: **never rely on relative phrases such as "the white card on the right"**; name the exact card (e.g. "the lower-right white card directly below the amber card") and land the arrowhead on a specific edge.

## 3. Over-connecting

Adding `draw exactly one connector line, no duplicate arrows` to the positive and `duplicate arrows` to the negative gave little benefit over the baseline (about 7/8 vs 6.5/8; only 1/4 passed all four checks).
**Do not add such constraints**; trim extra connectors by hand after generation.

## 4. Text and line breaks

- Chinese labels (`监控架构`, `抓取器`, `时序数据库`, `告警管理`, `Grafana 面板`) were correct in 4/4 renders.
- Code-style strings such as `up{job="api"}` (braces and quotes) and the number `15s` were correct in 4/4.
- Asking for "query on its own line" outside the quotes put query and `15s` on one line in 4/4.
- Putting **real line breaks inside the quoted string** produced the requested wrapping in 4/4 and rendered roughly 110 Chinese characters verbatim.

Corrected rule: **write visible text verbatim in quotes; to control line breaks put real newlines inside the quotes, not instructions outside them. Use Layout only when pixel-level positioning is required.**

**Long Chinese text:** a 174-character paragraph without line breaks rendered as gibberish in 3/3; inserting 11 real line breaks inside the quotes (12–18 characters per line) was verbatim-correct in 2/2. In-quote line breaks are a **necessary condition** for long Chinese text, not a styling trick. The portrait canvas uses `2:3 (Portrait Photo)`; see `assets/prompts/chinese_poster.txt`.

**Aspect ratio and font are controllable too:** `3:4 (Portrait Standard)` (1088×1456) resembles a common social-media card; `in a traditional Chinese serif Songti typeface` reliably produced Songti (plain `serif` was not stable), together with `the panel is tall and fills most of the poster`. See `assets/prompts/chinese_poster_serif.txt` and `assets/workflows/comfyui_25step_spectrum_portrait34.json`.

## 5. Cross-machine reproduction

The same prompt and seed on two machines (ComfyUI 0.43.1 and 0.46.0) gave identical composition and labels but different SHA256 values, with differences in icons and some connectors.
**prompt + seed reproduce structure, not pixels**; strict reproduction requires recording the server address and ComfyUI version.

## 6. Acceptance checklist

1. Run `scripts/check_diagram.py` for size and solid background (needs Pillow).
2. Inspect the spelling of every quoted string manually.
3. Inspect all eight arrow directions and look for extra connectors manually.
4. Sweep 3–4 seeds before picking; even eight do not guarantee zero defects (four checks all passed in 3/4).

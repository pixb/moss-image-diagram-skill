# Diagram type quick reference

Summarised from 12 comparison renders in the original experiment set. Copy a template from `assets/prompts/` and swap the subject.

## Verified types

| Type | Template | Hits | Key points |
|---|---|---|---|
| Architecture | `prometheus_architecture.txt` | 3/4 | Keep the long component-relationship clause; disambiguate references |
| Sequence diagram | `sequence_diagram.txt` | 3/3 | Write each `from X to Y carries "..."`; lifelines + time markers |
| Gantt chart | `gantt_chart.txt` | 3/3 | Time-axis ticks + task columns + `bar from MONTH to MONTH` |
| Comparison cards | `comparison_cards.txt` | 3/3 | Equal-width cards + accent strip + icon + title + description |
| Flowchart | `flowchart.txt` | 3/3 | Shape types + `yes`/`no` branch arrowheads |
| Layered architecture | `layered_architecture.txt` | 3/3 | `five horizontal bands + colored label box on the far left`, name each box; 2MP canvas |
| Stylized thumbnail | `stylized_thumbnail.txt` | 6/6 | Few large labels + product icons; quote every string, describe the background spatially, `--skip-background` in the gate |
| Dense infographic | custom draft (map reference coords to 1936×1088) | 3/3 | 12 labels + ~20 icons; one `text` item per label, one `object` item per shape; Layout keeps spatial fidelity |

## Generic skeleton

Write every prompt in this order for the best hit rate:

1. **Finished image**: `A finished flat-vector <type>, 16:9 landscape, modern minimal style, crisp hard edges.`
2. **Background**: `One single flat solid light-grey-blue field #F4F6F8 fills the entire canvas...`
3. **Title**: `At the top, the exact title "..." in large dark slate-blue sans-serif.`
4. **Subject**: describe block by block in spatial order; quote every visible string.
5. **Relationships**: write each arrow `from X to Y` and `arrowhead touching the ... edge of the target shape`.
6. **Palette**: `Strict palette only: ...`
7. **Exclusions**: `no gradients, no soft shadows, no 3D rendering, no perspective, no watermark.`

## Choosing a route

- **Natural look and correct arrow semantics** → prose route (default).
- **Exact text positions and editable reuse** → JSON Layout route.
- **Gradient cover** → use a positive gradient sentence and skip `check_diagram.py`'s solid-background check.
- **Imitate a cover / big-headline thumbnail with only a few short labels** → prose with `stylized_thumbnail.txt`; 6/6 seeds kept all 4 labels including Chinese. Layout is unnecessary here.
- **Dense infographic with many labels and icons** → JSON Layout. Measured on a 12-label dark-green causal infographic: prose also kept 12/12 labels correct, but the composition drifted (one gear oversized, the SUCCESS ribbon misplaced, the chain cropped, a looped pipeline drawn as a straight tube). Layout kept both text and placement. The advantage here is spatial fidelity, not text accuracy alone.
- **Strict line breaks** → put real newlines inside the quoted string, not instructions outside it.

## Still needs human inspection

- Arrow direction and extra connectors (especially in sequence diagrams)
- Count-based details (number of Gantt milestones)
- Small text (toolbars, micro-labels) may be garbled

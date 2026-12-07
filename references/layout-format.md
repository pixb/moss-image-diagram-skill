# Layout format and coordinates

The official Layout is a model input contract sharing the same text-conditioning channel as natural language.

## Two formats; never mix them

| | Editable draft | Model prompt |
|---|---|---|
| Coordinate space | `abs` (origin top-left) | `abs_centralized` (origin canvas centre) |
| Box order | `xyxy` = `[x1,y1,x2,y2]` | `yxyx` = `[y1,x1,y2,x2]` |
| Canvas size | `width` / `height` required, multiples of 16 | No width/height |
| Purpose | Human editing, versioning | Paste directly into the positive prompt |

Draft root fields: `width`, `height`, `bbox_coord_space`, `bbox_format`, `summary`, `items`.

- `summary.caption`: whole-image description; optional `meta`, `canvas` (`single`/`multi_panel`/`collage`), `palette`.
- `items[]`: each has `label` (`object`/`character`/`text`), `caption`, `bbox`; a `text` item also has `text` (verbatim visible text; `\n` means line break).
- Boxes may overlap; a box means a placement region, **not** that a border should be drawn.

## Compilation

```bash
python3 .agents/skills/moss-image-diagram-skill/scripts/compile_prompt.py \
  draft.json --output prompt.txt
```

`run_diagram.py --draft` does this automatically and saves the result as `<name>_prompt.txt`.

Conversion (for understanding only; do not write it by hand):

```
[y1 - H//2, x1 - W//2, y2 - H//2, x2 - W//2]
```

The compiler first rounds top-left down and bottom-right up to pixel boundaries, then subtracts the centre; invalid or out-of-bounds boxes fail loudly instead of being silently cropped.

## Rules

- Draft `width`/`height` must equal the actual output size. The bundled workflow outputs **1936×1088**.
- Changing resolution does not scale boxes; re-lay-out every box and recompile.
- One `text` item per independently placed element; different fonts do not require a split.
- Text length and font size must fit inside the box; change the composition rather than dropping text or squashing glyphs.
- `summary.caption` describes overall style and relationships; put element appearance in each item's `caption`.
- Compiler output is a single-line JSON; do not reformat it before pasting back.

## Common mistakes

- Sending a draft directly to the model (wrong origin; elements land outside the canvas).
- Hand-writing centre coordinates (floating point error and inconsistent rounding).
- Draft size disagreeing with output size (misplaced elements).
- Writing `abs` instead of `abs_centralized`, or omitting `bbox_format` (the compiler refuses).
- Expecting boxes to control arrow direction: Layout places elements only; connector endpoints and direction rely on the caption and are not fully reliable.

# Illustration × data card style (domain agnostic)

These are **style suggestions**, not hard rules, for title images on data-driven articles. Template: `assets/prompts/illustrated_data_card.txt` (a scaffold whose placeholders are filled by the article).

## Palette suggestions (our house look; swappable)

A warm, low-saturation paper palette with dark ink and three accents:

| Slot | Suggested value | Use |
|---|---|---|
| Background | `#FBF1C7` cream | One solid colour across the whole canvas |
| Card background | `#F2E5BC` light cream | Card fill |
| Neutral | `#D5C4A1` soft brown | Outlines, card borders |
| Ink | `#282828` / `#3C3836` | Titles, body text |
| Accent 1 | `#427B58` forest green | Primary metric / input side / main subject |
| Accent 2 | `#D65D0E` orange | Secondary metric / output side |
| Accent 3 | `#B57614` amber | Kicker / third semantic group |

- These are **suggestions**: any domain or palette works; keep the feel of "warm paper + dark ink + few precise accents".
- Three accents maximum, one colour one meaning; small text on light backgrounds must be dark enough.
- `[BACKGROUND]` … `[ACCENT_3]` in the template are slots; fill them with your chosen values.

## Illustration method (suggested)

- **One subject**: one concrete object or scene for the article's topic plus at most two supporting parts.
  A graphics card, microscope, bridge, coffee machine, telescope, gear or book — anything but "abstract tech".
- **Flat-vector**: hard edges, no gradients, no 3D, no perspective; dark ink outline + cream/tan fills + accent details.
- **Narrative arrow (optional)**: for an input→output story, draw one thick accent arrow labelled on its way into the subject, then a short trail of small accent squares leaving it, labelled on the way out. Put arrowheads on specific edges.
- Swap the domain by replacing `[SUBJECT]`, `[FLOW LABEL]` and `[OUTPUT LABEL]`; palette and layout can change too.
- Check every quoted label by eye after rendering; split long Chinese text as described in SKILL.md.

## Layout skeleton (suggested; add/remove cards freely)

1. Single solid background + a thin vertical bar on the left.
2. Large dark title at top-left + monospace subtitle below it in accent 1.
3. Lower two-thirds: illustration on the left, data cards on the right (two is a common count, not a rule).
4. Data cards have an accent top strip and a large number; aggregate note underneath.
5. **No bottom footer or credit band**; the image ends with its content.

## Acceptance and export

- Gate: `python3 scripts/check_diagram.py <png> --skip-background` (skip for light-background false positives).
- Manual: no checkerboard on the solid background, all quoted text correct, arrow direction correct; sweep 3–4 seeds.
- Export a cover: `magick <png> -filter Lanczos -resize 1200x675 -quality 95 cover.jpg` (change the ratio for the target platform).
- For structural precision and reproducibility use JSON Layout; for illustration feel use the prose template.

# Negative prompts: measured differences between three styles

Tests used the bundled 1936×1088 workflow at 25 steps with a fixed positive prompt; only the negative changed.

## official.txt (short official version)

```text
nsfw, worst quality, bad anatomy, watermark, jpeg artifact
```

Recommended by the official USERGUIDE and fine for general scenes. **In our light-background architecture tests both renders showed a faint checkerboard** (seeds 203/204), so the short version does not constrain the background enough.

## hybrid.txt (this skill's default)

```text
nsfw, worst quality, bad anatomy, watermark, jpeg artifact,
text gibberish, misspelled words, random letters,
checkerboard, transparency pattern
```

Three groups added to the official five:

- `checkerboard, transparency pattern`: stops the model reading "solid background" as a transparent checkerboard.
- `text gibberish, misspelled words, random letters`: suppresses spelling errors.

**Never add generic `text` to the negative**: it rejects the labels you actually want in the image.

## The earlier long `negative.txt`

In addition to the groups above it contained `3d render, smooth shading, blurry, anti-aliasing, gradient, soft shadow,
bokeh, photorealistic, frame, border, drop shadow, perspective, depth of field, dark background`.
It works for flat-vector architecture diagrams; the baseline `architecture.png` (seed 102) was generated with it.

## Recommendation

- Default to `assets/negatives/hybrid.txt`.
- Also pin the background in the positive prompt, for example
  `One single flat solid light-grey-blue background #F4F6F8, no checkerboard, no transparency pattern`;
  positive constraints and negative exclusions together are what make it stable.
- Do not write `transparent background` — the model really draws a checkerboard; for transparency use a background-removal tool after generation.
- When a word is misspelled (`HTTP` → `HTTG` in our tests), sweep more seeds first, then strengthen the negative; do not restructure the main prompt.

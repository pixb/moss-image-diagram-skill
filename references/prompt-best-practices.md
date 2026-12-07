# MOSS-Image prompt best practices (literature review)

Reviewed in 2026-11. Sources:

- Official USERGUIDE: <https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md>
- Prompt Enhancer skill: <https://github.com/OpenMOSS/MOSS-Image/blob/main/skills/moss-image-prompt-enhancer/SKILL.md>
- Layout draft specification: <https://github.com/OpenMOSS/MOSS-Image/blob/main/skills/moss-image-prompt-enhancer/references/layout.md>
- Technical report section 5.4.1: <https://arxiv.org/html/2610.23374>
- ComfyUI tutorial: <https://docs.comfy.org/tutorials/image/moss-image/moss-image>
- Community cross-check: <https://mossimage.studio/blog/moss-image-prompt-guide>

## Rules

1. **Describe the finished image, not a request.** Model training data are captions: write `A diagram with...`, not `Make me a diagram...`.
2. **Prose in English is primary** and has the most training data; Chinese is supported but less stable. Visible Chinese text should stay in Chinese verbatim.
3. **Put visible text in quotes verbatim**: case, punctuation and line breaks must match. Do not use placeholders such as `headline here`.
4. **Control line breaks yourself**: the model wraps automatically but not where you want; use real newlines or `\n`. The technical report also observed that explicit breaks let the model settle each line's characters earlier, helping rendering.
5. **Detailed prompts clearly beat short ones** (section 5.4.1 Elo): short 1081.70, detailed 1509.21, direct expansion 1541.45, natural-language Layout plan 1506.20, **JSON Layout 1622.87**.
6. **Use Layout when position matters**: posters, multi-panel layouts, fixed text positions, controlled element relationships. Many details alone do not imply Layout.
7. **Keep the negative short** (official advice): `nsfw, worst quality, bad anatomy, watermark, jpeg artifact`. Light backgrounds need extra checkerboard exclusions; see `negative-prompts.md`.
8. **Resolution**: 1M / 1.5M / 2M total pixels, side lengths multiples of 16; short prompts can use a higher CFG (official Base 3.0–6.0).
9. **Disable enhancers that rewrite prompts**: `enable_prompt_enhancer` in ComfyUI templates can drop Layout; the bundled workflows connect `CLIPTextEncode` directly.

## Implications for technical diagrams

- Architecture diagrams are dense in "text + spatial relationships"; official data supports detailed captions and Layout when positions must be exact.
- Icon semantics and arrow direction are relationships, not positions; Layout boxes cannot control them. Describe them in the caption and pick a seed manually.
- Generated images are **illustrations**; for precise editable vector diagrams use Mermaid / Excalidraw / code.

## Official recommended inference parameters (USERGUIDE)

- 1M/1.5M/2M pixels (multiples of 16); best quality at **≥50 steps**, CFG **3.0** (3–6), Euler, Shift 5.0.
- CFG 3.0 is enough for long prompts; short prompts can raise it.
- The bundled 25-step / CFG 2.5 / er_sde / Spectrum workflow is faster; for misspelled text in dense tables, raise steps or switch to JSON Layout.
- The official short negative is enough: `nsfw, worst quality, bad anatomy, watermark, jpeg artifact`.

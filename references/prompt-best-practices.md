# MOSS-Image 提示词最佳实践（网络调研）

查阅于 2026-11。来源：

- 官方 USERGUIDE：<https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md>
- Prompt Enhancer skill：<https://github.com/OpenMOSS/MOSS-Image/blob/main/skills/moss-image-prompt-enhancer/SKILL.md>
- Layout 草稿规范：<https://github.com/OpenMOSS/MOSS-Image/blob/main/skills/moss-image-prompt-enhancer/references/layout.md>
- 技术报告 §5.4.1：<https://arxiv.org/html/2610.23374>
- ComfyUI 教程：<https://docs.comfy.org/tutorials/image/moss-image/moss-image>
- 社区交叉验证：<https://mossimage.studio/blog/moss-image-prompt-guide>

## 规则

1. **描述成品图，不是请求**。模型训练数据是 caption；写 `A diagram with...` 而不是 `Make me a diagram...`。
2. **英文散文为主**，训练量最多；中文也支持，但英文更稳。要显示的中文字保留中文原样。
3. **可见文字放引号并原样写**：大小写、标点、换行都要一致。不要写 `headline here` 之类的占位符。
4. **自己控制换行**：模型会自动换行但位置未必如愿；用真实换行或 `\n`。技术报告还观察到显式换行能让模型更早确定每行字符，有助于渲染。
5. **详细提示词远胜短提示词**（§5.4.1 Elo）：short 1081.70、detailed 1509.21、直接扩写 1541.45、自然语言版 Layout 计划 1506.20、**JSON Layout 1622.87**。
6. **Layout 用于位置重要时**：海报、多分格、固定文字位置、多元素关系。细节多不等于需要 Layout。
7. **negative 保持简短**（官方建议）：`nsfw, worst quality, bad anatomy, watermark, jpeg artifact`。但浅底图要额外排除棋盘格，见 `negative-prompts.md`。
8. **分辨率**：总像素 1M／1.5M／2M，边长 16 的倍数；短提示词可适当提高 CFG（官方 Base 3.0–6.0）。
9. **关闭会改写提示词的 enhancer**：ComfyUI 模板的 `enable_prompt_enhancer` 可能丢掉 Layout；本机工作流直连 `CLIPTextEncode`，天然满足。

## 对技术图的推论

- 架构图属于「文字＋空间关系密集」的图形，官方数据支持用详细 caption，位置严格时用 Layout。
- 图标语义与箭头方向属于「关系」而非「位置」，Layout 的框管不到，仍要靠 caption 描述，并扫 seed 人工挑。
- 图的用途是**配图/示意**；文档级精确矢量图请用 Mermaid／Excalidraw／代码绘制。

## 官方推荐推理参数（USERGUIDE）

- 分辨率 1M/1.5M/2M 像素（16 的倍数）；最佳 **≥50 步**，CFG **3.0**（3–6），Euler，Shift 5.0。
- 长提示词 CFG 3.0 足够；短提示词可适当提高 CFG。
- 本机 25 步 + CFG 2.5 + er_sde/Spectrum 更快；复杂表格/密集文字若拼错，先试提高步数或改用 JSON Layout。
- 官方短 negative 足够：`nsfw, worst quality, bad anatomy, watermark, jpeg artifact`。

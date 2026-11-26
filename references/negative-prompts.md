# Negative 提示词：三种写法的实测差异

本机 1936×1088、MOSS-Image-SFT 25 步，固定正向提示词，只换 negative。

## official.txt（官方短版）

```text
nsfw, worst quality, bad anatomy, watermark, jpeg artifact
```

官方 USERGUIDE 推荐，通用场景够用。**但本项目的浅底架构图实测两张都出现淡棋盘格背景**
（seed 203/204），说明短版不足以约束背景。

## hybrid.txt（本 skill 默认）

```text
nsfw, worst quality, bad anatomy, watermark, jpeg artifact,
text gibberish, misspelled words, random letters,
checkerboard, transparency pattern
```

在官方 5 个之外补三组：

- `checkerboard, transparency pattern`：压制模型把「纯色背景」理解成透明棋盘格。
- `text gibberish, misspelled words, random letters`：压拼写错误。

**注意不要写泛化的 `text`**：那会连图中必须出现的标签一起否掉。

## negative.txt（项目早期长版）

除上面几组外还有 `3d render, smooth shading, blurry, anti-aliasing, gradient, soft shadow,
bokeh, photorealistic, frame, border, drop shadow, perspective, depth of field, dark background` 等。
对扁平矢量风架构图有效，基线成品 `architecture.png`（seed 102）就是用这版生成的。

## 推荐

- 默认用 `assets/negatives/hybrid.txt`。
- 正向提示词里也要写死背景，例如
  `One single flat solid light-grey-blue background #F4F6F8, no checkerboard, no transparency pattern`；
  正向约束与 negative 排除同时做才稳。
- 不要写 `transparent background`——模型真的会画棋盘格；要透明请在生成后用去背工具（另一个 skill）。
- 出现拼错字（实测 `HTTP` → `HTTG`）时，优先多扫 seed，其次加强 negative，不要改主提示词结构。

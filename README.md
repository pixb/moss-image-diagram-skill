# moss-image-diagram-skill

用 MOSS-Image 生成带准确文字的技术图／架构图／信息图，保存 PNG＋提示词＋可编辑 Layout 草稿。
与 `moss-image-asset-skill` 分工：那个做像素素材后处理，这个做成品图生成。

## 安装

```bash
git clone ssh://git@192.168.1.3:2222/pix/moss-image-diagram-skill.git \
  .agents/skills/moss-image-diagram-skill
```

或作为既有项目的 submodule：

```bash
git submodule add ssh://git@192.168.1.3:2222/pix/moss-image-diagram-skill.git \
  .agents/skills/moss-image-diagram-skill
```

## 依赖

- ComfyUI 默认 `http://192.168.1.8:8188`，已加载 MOSS-Image-SFT、Qwen3.5-9B（type `moss_image`）、Flux2-VAE。
  项目根目录 `.env` 可写 `COMFYUI_URL=http://...:8188` 覆盖；显式 `--server` 优先级最高。
- 自带 `assets/workflows/comfyui_25step_spectrum.json`（25 步 / CFG 2.5 / er_sde / Spectrum 加速）。
- Python 3.10+；生图链路只依赖标准库，`compile_prompt.py` 来自 OpenMOSS 官方 prompt-enhancer。
  `check_diagram.py` 需要 Pillow，可用 ComfyUI 的 venv python 执行；
  `--ocr-prompt` 另需 tesseract 与 `eng+chi_sim` 训练数据（放在 `~/.local/share/tessdata`）。

## 用法

详见 `SKILL.md`。最常用：

```bash
S=.agents/skills/moss-image-diagram-skill/scripts
A=.agents/skills/moss-image-diagram-skill/assets

python3 $S/run_diagram.py --draft $A/layouts/prometheus_layout_draft.json \
  --outdir out --name arch --seed 101 --seeds 3

python3 $S/run_diagram.py --prompt out/prose.txt \
  --outdir out --name arch_prose --seed 201 --seeds 3
```

## 目录

```
scripts/
  run_diagram.py      一条命令：编译提示词 → 生图 → 保存产物
  compile_prompt.py   官方 Layout 编译器（草稿 → 模型提示词）
  comfy_run.py        ComfyUI 提交／轮询／下载
  config.py           ComfyUI 地址解析（--server > .env > 默认）
  check_diagram.py    轻量门禁：尺寸／纯色背景（需 Pillow）
  tests/              地址解析单元测试
assets/
  workflows/          25 步 Spectrum 工作流（横版 + 2:3 竖版）
  layouts/            Prometheus Layout 草稿示例
  prompts/            已验证模板：架构图／时序图／甘特图／图卡／流程图
  negatives/          official.txt / hybrid.txt
references/           提示词规则、Layout 格式、negative 实测、案例与迭代结论
```

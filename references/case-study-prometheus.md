# 案例：Prometheus 架构图

完整探究记录见项目内 `prometheus/README.md`。本文件只留可被 agent 复用的结论。

## 实验矩阵

| 实验 | 正向 | negative | 结果 |
|---|---|---|---|
| A 散文（101–105） | 散文，按左→中→上→右→下描述组件与箭头，标签加引号，锁定色盘 | 长版（含棋盘格／错字排除） | 5/5 可用，背景干净、文字正确；箭头语义最好；s102 最佳 |
| B 散文＋官方短 negative（203–204） | 同 A | official.txt | 两张都出现棋盘格背景 |
| C Layout v1（201–202） | 官方编译器输出 | official.txt | 文字位置精准、背景干净；s201 把 `HTTP` 拼成 `HTTG`；容器下方留白多 |
| D Layout v2（301–303） | 收紧框＋在 `summary.caption` 描述箭头 | hybrid.txt | 文字 3/3 正确、版面紧凑、箭头带箭头；告警箭头变双向、芯片到 Grafana 有杂线 |

## 结论

- 要视觉自然、箭头语义正确 → 散文路线，成品 `architecture.png`。
- 要文字位置精确、可编辑复用 → Layout 路线，成品 `architecture_layout.png`；草稿见 `assets/layouts/prometheus_layout_draft.json`。
- 两条路线都要扫 3–5 个 seed 再挑：文字准确率很高，但箭头方向、图标语义只有部分 seed 正确。

## 复现

```bash
S=.agents/skills/moss-image-diagram-skill/scripts
A=.agents/skills/moss-image-diagram-skill/assets

python3 $S/run_diagram.py --draft $A/layouts/prometheus_layout_draft.json \
  --outdir prometheus --name arch --seed 301 --seeds 3

python3 $S/run_diagram.py --prompt prometheus/prompt.txt \
  --outdir prometheus --name arch_prose --seed 101 --seeds 5
```

## 本机参数

MOSS-Image-SFT `moss_image_sft_int8_convrot.safetensors` + `qwen3.5_9b_int8_convrot.safetensors`
（type `moss_image`）+ `flux2-vae_small.safetensors`；SpectrumMOSS 25 步、CFG 2.5、
`er_sde`/`simple`、1936×1088（16:9 2MP）。

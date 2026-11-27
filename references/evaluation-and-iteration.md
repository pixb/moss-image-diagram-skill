# 评估与迭代（实测结论）

来源：`prometheus/tests/` 下的 24 张对照图与报告（arrow_ablation 20 张、overdraw 8 张、
text_stress 4 张、cross_machine 1 张）。结论按对提示词的影响排序。

## 1. 箭头措辞

| 写法 | 目标箭头正确 | 内容齐全 | 结论 |
|---|---|---|---|
| 长段：箭头与组件描述写在一起（A/E） | 6.9/8 → 7.5/8 | 8/8 | **最佳**，保留 |
| 只写 `arrows connect the boxes`（B） | 2.0/8 | 0/4 | 右侧组件整块消失 |
| 拆成 `X points into Y` 短句（C） | 4.0/8 | 0/4 | 漏掉靠后的 GRAFANA / REMOTE STORAGE |
| JSON Layout（D） | 4.0/8 | 4/4 | 位置精确，关系更弱 |

**那段长文字同时充当内容清单，不能删也不能拆。**

## 2. 指代必须消歧

- 模糊：`a white card on the right containing "GRAFANA / API"` → 8/8 张把 GRAFANA 错连到 Alertmanager 或悬空。
- 改后：`the lower-right white card directly below the amber card, containing "GRAFANA / API"` → 错连降到 1/4。
- 模糊：`from SERVICE DISCOVERY down into RETRIEVAL` → 2/8 张箭头反向。
- 改后：`from SERVICE DISCOVERY downward, with the arrowhead touching the top edge of the orange container` → 0/4 反向。

原则：**不要只说「右边的白卡」这类相对位置**，要说「琥珀色卡片正下方的右下白卡」，
并把箭头尖端落到具体边缘上。

## 3. 过度连线

在正向加 `draw exactly one connector line, no duplicate arrows`、负向加 `duplicate arrows`，
与同机对照相比收益很小（约 7/8 vs 6.5/8；四项全过都只有 1/4）。
**不要加这类约束**，多余连线按生成后人工修整处理。

## 4. 文字与换行

- 中文标签（`监控架构`、`抓取器`、`时序数据库`、`告警管理`、`Grafana 面板`）4/4 正确。
- 代码式字符串 `up{job="api"}`（含大括号与引号）与数字 `15s` 4/4 正确。
- 只在引号外要求「query 单独一行」时，4/4 都把 query 与 `15s` 放在同一行。
- 但在长文本测试中，把三行正文作为**引号内的真实换行**写进提示词后，4/4 都按预期换行，
  且约 110 字中文正文逐字正确（见 `prometheus/tests/long_text/REPORT.md`）。

修正后的原则：**可见文字用引号原样写即可；要控制换行，就把真实换行放进引号里的字符串，
而不是在引号外下指令。只有需要精确像素级定位时才用 Layout。**

**长中文的强化验证**：174 字中文段落不拆行时 3/3 全部渲染成乱码；
在引号内按目标版面插入 11 个真实换行（每行 12–18 字）后 2/2 逐字正确。
所以「引号内真实换行」不只是排版技巧，而是长中文渲染的**必要条件**（见
`prometheus/tests/replication/portrait/REPORT.md`）。竖版画布把 ResolutionSelector 改成
`2:3 (Portrait Photo)` 即可，模板见 `assets/prompts/chinese_poster.txt`。

**画布比例与字体也可控**：换成 `3:4 (Portrait Standard)`（1088×1456）更接近常见小红书图卡；
正文写 `in a traditional Chinese serif Songti typeface` 能稳定出宋体（只写 `serif` 不够稳），
同时要写 `the panel is tall and fills most of the poster`。模板见
`assets/prompts/chinese_poster_serif.txt` 与 `assets/workflows/comfyui_25step_spectrum_portrait34.json`。

## 5. 跨机复现

同一 prompt + seed 在 192.168.1.8（ComfyUI 0.43.1）与 192.168.1.21（0.46.0）出图：
构图与标签一致，SHA256 不同，图标与个别连线有差异。
**prompt + seed 复现结构，不复现像素**；严格复现要记录服务器地址与 ComfyUI 版本。

## 6. 验收清单

1. 运行 `scripts/check_diagram.py` 检查尺寸与纯色背景（需 Pillow）。
2. 人工核对每个引号内文字拼写。
3. 人工核对 8 组箭头方向与是否存在多余连线。
4. 扫 3–4 个 seed 再挑；8 个也不保证零瑕疵（实测四项全过 3/4）。

# 图类型速查

从 `prometheus/tests/types/` 的 12 张实测图总结。可直接复制
`assets/prompts/` 下的模板再改主题。

## 已验证类型

| 类型 | 模板 | 命中 | 关键点 |
|---|---|---|---|
| 架构图 | `prometheus_architecture.txt` | 3/4 | 组件关系长段不能删；指代要消歧 |
| 时序图 | `sequence_diagram.txt` | 3/3 | 逐条写 `from X to Y carries "..."`，lifeline + 时间标记 |
| 甘特图 | `gantt_chart.txt` | 3/3 | 时间轴刻度 + 任务列 + `bar from MONTH to MONTH` |
| 比较图卡 | `comparison_cards.txt` | 3/3 | 等宽卡片 + accent strip + 图标 + 标题 + 描述 |
| 流程图 | `flowchart.txt` | 3/3 | 形状种类 + `yes`/`no` 分支箭头落点 |
| 分层架构图 | `layered_architecture.txt` | 3/3 | `five horizontal bands + colored label box on the far left`，每个盒子逐条点名；2MP 画布 |

## 通用骨架

每段提示词都按这个顺序写，命中率最高：

1. **成品描述**：`A finished flat-vector <type>, 16:9 landscape, modern minimal style, crisp hard edges.`
2. **背景**：`One single flat solid light-grey-blue field #F4F6F8 fills the entire canvas...`
3. **标题**：`At the top, the exact title "..." in large dark slate-blue sans-serif.`
4. **主体**：按空间顺序逐块写，每个文字用引号包住。
5. **关系**：逐条写箭头 `from X to Y`，并写 `arrowhead touching the ... edge of the target shape`。
6. **色盘**：`Strict palette only: ...`
7. **排除**：`no gradients, no soft shadows, no 3D rendering, no perspective, no watermark.`

## 按需选择

- 要**视觉自然、箭头语义正确** → 散文路线（默认）。
- 要**文字位置精确、可编辑复用** → JSON Layout 路线。
- 要**渐变封面** → 用品牌渐变正向句，跳过 `check_diagram.py` 的纯色背景检查。
- 要**严格换行** → 把真实换行放进引号里的字符串；不要只在引号外下指令。

## 仍需人工确认

- 箭头方向与多余连线（时序图尤其明显）
- 数量类细节（甘特图里程碑数量）
- 小字（工具栏、微型标签）可能乱码

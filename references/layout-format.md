# Layout 格式与坐标

官方 Layout 是模型输入契约，与自然语言共享同一条 text-conditioning 通道。

## 两种格式，不要混用

| | 可编辑草稿 | 模型提示词 |
|---|---|---|
| 坐标空间 | `abs`（左上角原点） | `abs_centralized`（画布中心原点） |
| 框顺序 | `xyxy` = `[x1,y1,x2,y2]` | `yxyx` = `[y1,x1,y2,x2]` |
| 画布尺寸 | 必须写 `width` / `height`，16 的倍数 | 不写宽高 |
| 用途 | 人工编辑、版本保存 | 直接粘贴进 positive prompt |

根对象字段（草稿）：`width`、`height`、`bbox_coord_space`、`bbox_format`、`summary`、`items`。

- `summary.caption`：整图描述；可选 `meta`、`canvas`（`single`/`multi_panel`/`collage`）、`palette`。
- `items[]`：每项 `label`（`object`/`character`/`text`）、`caption`、`bbox`；`text` 项还要有 `text`（原样可见文字，`\n` 表示换行）。
- 允许框重叠；框表示摆放范围，**不代表要画边框**。

## 编译

```bash
python3 .agents/skills/moss-image-diagram-skill/scripts/compile_prompt.py \
  draft.json --output prompt.txt
```

`run_diagram.py --draft` 会自动做这一步，并把编译结果保存为 `<name>_prompt.txt`。

换算（仅供理解，不要手写）：

```
[y1 - H//2, x1 - W//2, y2 - H//2, x2 - W//2]
```

编译器会先按像素边界 enclose 左上向下取整、右下向上取整，再减中心；非法／越界框直接报错，不会静默裁剪。

## 规则

- 草稿的 `width`/`height` 必须等于实际出图尺寸。本机工作流出图 **1936×1088**。
- 换分辨率不会自动缩放框；改尺寸要重排全部框并重新编译。
- 每个需要独立摆放的元素一个 `text` 项；只要字体不同不必拆分。
- 文字长度与字号要能在框内放下；放不下就改构图，不要删文案或压扁字形。
- `summary.caption` 描述整体风格与关系；元素外观写进各项 `caption`。
- 编译输出是单行 JSON，不要重新格式化后再贴回提示词。

## 常见错误

- 把草稿直接送进模型（坐标原点错了，元素全跑到画面外）。
- 手写中心坐标（浮点误差、取整规则不一致）。
- 草稿尺寸与出图尺寸不符（元素错位）。
- 把 `abs` 写成 `abs_centralized` 或漏掉 `bbox_format`（编译器会拒绝）。
- 以为框能控制箭头方向：Layout 只能框元素，连线端点与指向仍靠 caption 描述，且不可完全信赖。

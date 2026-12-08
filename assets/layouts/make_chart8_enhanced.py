import json

W, H = 1936, 1088
items = []

def add(label, caption, bbox, text=None):
    it = {"label": label, "caption": caption, "bbox": list(bbox)}
    if text is not None:
        it["text"] = text
    items.append(it)

def txt(caption, text, bbox):
    add("text", caption, bbox, text)

def obj(caption, bbox):
    add("object", caption, bbox)

def panel(x, y, x2, y2, title, accent):
    obj("A light cream rounded panel with a thin dark charcoal border, flat vector.", (x, y, x2, y2))
    obj(f"A solid {accent} rounded title band, flat vector.", (x, y, x2, y+44))
    txt("Cream bold sans-serif text.", title, (x+46, y+7, x2-10, y+39))

def hbars(x, y, w, title, accent, rows, note):
    x2 = x + w
    panel(x, y, x2, y+430, title, accent)
    for i, (lab, val, color) in enumerate(rows):
        ry = y + 76 + i*72
        bw = int((val / rows[0][1]) * (w-230))
        obj(f"A solid {color} horizontal bar, flat vector.", (x+150, ry, x+150+bw, ry+38))
        hx1 = x + 160
        hx2 = max(x + 150 + bw - 10, hx1 + 6)
        obj("A thin cream highlight line inside the bar, flat vector.", (hx1, ry+8, hx2, ry+12))
        txt("Dark charcoal sans-serif text.", lab, (x+10, ry+4, x+142, ry+34))
        txt("Bold dark monospace text.", str(val), (x2-72, ry+4, x2-8, ry+34))
    txt("Small muted dark sans-serif text.", note, (x+10, y+390, x2-10, y+420))

def vbars(x, y, w, title, accent, rows, note):
    x2 = x + w
    panel(x, y, x2, y+430, title, accent)
    obj("A thin muted-tan horizontal rule, flat vector.", (x+30, y+340, x2-20, y+343))
    n = len(rows)
    gap = (w-70) / n
    for i, (lab, val, color) in enumerate(rows):
        bx = x + 40 + i*gap
        top = y + 330 - (val / rows[0][1]) * 220
        obj(f"A solid {color} vertical bar, flat vector.", (bx, top, bx+50, y+340))
        obj("A thin cream highlight line inside the bar, flat vector.", (bx+8, top+8, bx+12, y+330))
        txt("Bold dark monospace text.", str(val), (bx-6, top-32, bx+56, top-4))
        txt("Dark charcoal sans-serif text.", lab, (bx-14, y+348, bx+64, y+378))
    txt("Small muted dark sans-serif text.", note, (x+10, y+390, x2-10, y+420))

def line1(x, y, w, title, accent, color, val1, val2, lab1, lab2, note):
    x2 = x + w
    panel(x, y, x2, y+430, title, accent)
    ax1, ax2 = x+38, x2-20
    ay1, ay2 = y+90, y+325
    obj("A thin muted-tan horizontal rule, flat vector.", (ax1, ay2, ax2, ay2+4))
    obj("A thin muted-tan vertical rule, flat vector.", (ax1-4, ay1, ax1, ay2))
    x1 = x+80; xb = x+270
    y1 = y+288; yb = y+125
    obj(f"A thin {color} diagonal polyline, flat vector.", (x1, yb, xb, y1))
    obj(f"A small {color} filled circle, flat vector.", (x1-9, y1-9, x1+9, y1+9))
    obj(f"A small {color} filled circle, flat vector.", (xb-9, yb-9, xb+9, yb+9))
    txt(f"Dark {color} monospace text.", val1, (x1+10, y1-38, x1+90, y1-8))
    txt(f"Dark {color} monospace text.", val2, (xb-80, yb-38, xb+10, yb-8))
    txt("Dark charcoal monospace text.", lab1, (x1-36, ay2+8, x1+36, ay2+34))
    txt("Dark charcoal monospace text.", lab2, (xb-36, ay2+8, xb+36, ay2+34))
    txt("Small muted dark sans-serif text.", note, (x+8, y+384, x2-8, y+414))

def donut(x, y, w, title, accent):
    x2 = x + w
    panel(x, y, x2, y+430, title, accent)
    obj("A fully closed donut ring, forest green with a small muted tan segment, flat vector.", (x+125, y+120, x+325, y+320))
    txt("Large bold dark monospace text.", "87.8%", (x+150, y+195, x+300, y+240))
    obj("A small forest-green square swatch, flat vector.", (x+30, y+140, x+54, y+164))
    obj("A small muted-tan square swatch, flat vector.", (x+30, y+180, x+54, y+204))
    txt("Dark charcoal sans-serif text.", "hit", (x+62, y+136, x+110, y+168))
    txt("Dark charcoal sans-serif text.", "miss", (x+62, y+176, x+120, y+208))
    txt("Dark monospace text.", "3967390 / 4517760", (x+20, y+382, x2-10, y+414))

def table(x, y, w, title, accent, headers, rows, note):
    x2 = x + w
    panel(x, y, x2, y+430, title, accent)
    obj("A slightly darker accent header band, flat vector.", (x, y+52, x2, y+86))
    c1 = x+10; c2 = x+int(w*0.42); c3 = x+int(w*0.70)
    txt("Cream bold sans-serif text.", headers[0], (c1, y+57, c2-6, y+82))
    txt("Cream bold sans-serif text.", headers[1], (c2, y+57, c3-6, y+82))
    txt("Cream bold sans-serif text.", headers[2], (c3, y+57, x2-8, y+82))
    for i, row in enumerate(rows):
        ry = y + 92 + i*72
        obj("A very light tinted rounded row band, flat vector.", (x+6, ry, x2-6, ry+64))
        txt("Dark charcoal sans-serif text.", row[0], (c1, ry+14, c2-6, ry+50))
        txt("Dark charcoal monospace text.", row[1], (c2, ry+14, c3-6, ry+50))
        txt("Dark charcoal monospace text.", row[2], (c3, ry+14, x2-8, ry+50))
    txt("Small muted dark sans-serif text.", note, (x+8, y+390, x2-8, y+420))

obj("A thin forest-green vertical bar along the far left edge.", (0, 0, 16, H))
txt("Large dark charcoal sans-serif heading.", "QWEN4-35B-A3B - CHART LAB 8", (40, 18, 1050, 86))
txt("Dark green monospace subheading.", "8 panels: bars / lines / donut / table - 2026-12", (40, 92, 1050, 138))
for x, label, value, cap in [
    (1080, "TOP PREFILL", "15907", "chip"), (1284, "TOP DECODE", "1090", "bolt"),
    (1488, "CACHE HIT", "87.8%", "target"), (1692, "TTFT 128K", "29.2 s", "clock"),
]:
    obj("A light cream rounded card with a thin dark charcoal border, flat vector.", (x-6, 16, x+200, 116))
    obj(f"A small flat-vector {cap} icon, decorative only.", (x, 32, x+36, 68))
    txt("Small dark sans-serif text.", f"{label}\n{value}", (x+42, 24, x+196, 112))

hbars(40, 160, 456, "PREFILL TOP 4", "#427B58",
      [("RX 9070", 15907, "#427B58"), ("6000D Basalt", 15774, "#D65D0E"),
       ("170HX", 12860, "#D65D0E"), ("R9700", 9600, "#427B58")],
      "tok/s; different context lengths")
line1(510, 160, 456, "TTFT - 5070", "#D65D0E", "#427B58", "5.2 s", "29.2 s", "32.8K", "128K", "single series: 5070")
line1(980, 160, 456, "TTFT - 170HX", "#D65D0E", "#D65D0E", "5.82 s", "27.55 s", "64K", "256K", "single series: 170HX")
donut(1450, 160, 446, "EXPERT CACHE HIT", "#B57614")

vbars(40, 600, 456, "DECODE TIERS", "#427B58",
      [("6000", 1090, "#427B58"), ("170HX", 736, "#D65D0E"),
       ("3090", 586, "#B57614"), ("5070", 170, "#427B58")],
      "output types differ")
hbars(510, 600, 456, "ENGINE PREFILL", "#427B58",
      [("Basalt", 15774, "#427B58"), ("Maya", 5304, "#D65D0E"),
       ("Strata", 2805, "#D65D0E"), ("llama.cpp", 1172, "#B57614")],
      "fourth row: Strix Halo reference")
vbars(980, 600, 456, "48G DECODE", "#427B58",
      [("P5000", 302, "#427B58"), ("4-way", 278, "#D65D0E"),
       ("4090D", 180, "#B57614"), ("peak", 263, "#427B58")],
      "4-way 278 pseudo; SGLang true")
table(1450, 600, 446, "APPLE UMA", "#427B58", ("MODEL", "PREFILL", "DECODE"),
      [("M5 Max", "5825", "166.8"), ("M5 Pro", "2860", "103"),
       ("M1 Max", "500", "61"), ("M5/M1", "11.7x", "2.7x")],
      "oMLX 0.8.5; 3B active")

def panel_of(it):
    x1, y1, x2, y2 = it["bbox"]
    cx, cy = (x1+x2)/2, (y1+y2)/2
    if cy < 150: return 0
    if cy < 595:
        return 1 if cx < 505 else (2 if cx < 975 else (3 if cx < 1445 else 4))
    return 5 if cx < 505 else (6 if cx < 975 else (7 if cx < 1445 else 8))

groups = {i: [] for i in range(9)}
for it in items:
    groups[panel_of(it)].append(it)
ordered = []
for k in range(9):
    ordered += [i for i in groups[k] if i["label"] != "text"] + [i for i in groups[k] if i["label"] == "text"]

d = {
    "width": W, "height": H, "bbox_coord_space": "abs", "bbox_format": "xyxy",
    "summary": {
        "meta": ["technical chart dashboard", "eight panels", "flat vector"],
        "canvas": "multi_panel",
        "palette": ["#FBF1C7", "#F2E5BC", "#D5C4A1", "#282828", "#427B58", "#D65D0E", "#B57614"],
        "caption": "A dense flat-vector chart dashboard with eight panels on one solid cream #FBF1C7 field, crisp hard edges, no gradients, no 3D, no perspective, no checkerboard, no numeric y-axis ticks. A header with title, subtitle and four KPI tiles. Top row: a horizontal bar chart, two single-series line charts each with two circles, and a donut with a centre number. Bottom row: a vertical bar chart, a second horizontal bar chart, a second vertical bar chart and a compact table. Each line panel is self-contained. All positions come from the boxes, and the only text in the image is the text listed in the items, with no other text.",
    },
    "items": ordered,
}
out = "/var/folders/hp/mp3mgg8d7sg8nkf_w4sv4m_40000gn/T/opencode/moss-restyl/chart8_enhanced_draft.json"
json.dump(d, open(out, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print("items:", len(ordered), "->", out)

from html import escape
from pathlib import Path


OUT = Path("/Users/macbookair/Documents/Codex/2026-06-11/gepa-aipass/outputs")
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1600, 1280


def rect(x, y, w, h, fill, stroke="#d0d5dd", rx=8, extra=""):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" {extra}/>'
    )


def text(x, y, value, size=20, weight=500, fill="#172033", anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(str(value))}</text>'
    )


def line(x1, y1, x2, y2, stroke="#98a2b3", width=2, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def path(d, stroke, width=3, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def circle(cx, cy, r, fill, stroke="#ffffff", sw=2):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def arrow(x1, y1, x2, y2, stroke="#475467", width=2.2):
    return line(x1, y1, x2, y2, stroke, width, "marker-end='url(#arrow)'")


def card(x, y, w, h, title, value, sub, color):
    return "\n".join(
        [
            rect(x, y, w, h, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"),
            text(x + 22, y + 34, title, 18, 750, "#344054"),
            text(x + 22, y + 78, value, 29, 850, color),
            text(x + 22, y + 108, sub, 15, 500, "#667085"),
        ]
    )


blue = "#2563eb"
green = "#059669"
orange = "#f97316"
purple = "#7c3aed"
red = "#dc2626"
ink = "#172033"
muted = "#667085"
grid = "#e5e7eb"


svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    "<defs>",
    "<filter id='shadow' x='-20%' y='-20%' width='140%' height='140%'>",
    "<feDropShadow dx='0' dy='8' stdDeviation='10' flood-color='#111827' flood-opacity='0.08'/>",
    "</filter>",
    "<marker id='arrow' markerWidth='12' markerHeight='12' refX='10' refY='6' orient='auto'>",
    "<path d='M2,2 L10,6 L2,10 Z' fill='#475467'/>",
    "</marker>",
    "</defs>",
    "<style>text { font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif; } .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }</style>",
    rect(0, 0, W, H, "#f6f7fb", "none", 0),
]


# Header
svg.append(text(70, 72, "GEPA 960 预算 mini4 实验结果", 38, 850, ink))
svg.append(text(70, 114, "重点观察：预算从 640 提升到 960 后，候选探索增加，但全局最佳分未继续刷新", 22, 500, muted))
svg.append(text(70, 150, "样本 104 | train 88 | validation 16 | candidate_mode=prompt | components=system_prompt | minibatch=4", 17, 600, "#475467"))


# Metric cards
cards = [
    ("最佳验证分", "0.8853", "低于 640/mini4 的 0.8953", green),
    ("候选数量", "29", "比 640/mini4 多 6 个", blue),
    ("预算消耗", "965", "比 640/mini4 多 323 calls", orange),
    ("最佳候选", "program 24", "Iteration 54 才刷新 best", purple),
]
for i, c in enumerate(cards):
    svg.append(card(70 + i * 370, 190, 340, 130, *c))


# Budget comparison
x0, y0, w0, h0 = 70, 360, 700, 340
svg.append(rect(x0, y0, w0, h0, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x0 + 24, y0 + 42, "预算增加后的整体变化", 24, 850, ink))
svg.append(text(x0 + 24, y0 + 72, "候选数继续增加，但 best score 在 640 后开始平台化", 16, 500, muted))

runs = [
    ("320 tagged", 320, 11, 0.8409375),
    ("640 mini4", 642, 23, 0.8953125),
    ("960 mini4", 965, 29, 0.8853125),
]
plot_x, plot_y, plot_w, plot_h = x0 + 82, y0 + 120, 390, 150
min_s, max_s = 0.82, 0.91

def px(i):
    return plot_x + i * (plot_w / 2)


def py(score):
    return plot_y + plot_h * (1 - (score - min_s) / (max_s - min_s))


for s in [0.84, 0.87, 0.90]:
    yy = py(s)
    svg.append(line(plot_x, yy, plot_x + plot_w, yy, grid, 1))
    svg.append(text(plot_x - 12, yy + 5, f"{s:.2f}", 12, 500, "#98a2b3", anchor="end"))

score_path = "M " + " L ".join(f"{px(i):.1f} {py(score):.1f}" for i, (_, _, _, score) in enumerate(runs))
svg.append(path(score_path, green, 4))
for i, (label, calls, cand, score) in enumerate(runs):
    x, y = px(i), py(score)
    svg.append(circle(x, y, 7, green))
    svg.append(text(x, y - 18, f"{score:.4f}", 13, 800, green, anchor="middle"))
    svg.append(text(x, plot_y + plot_h + 32, label, 13, 700, "#344054", anchor="middle"))
    svg.append(text(x, plot_y + plot_h + 55, f"{calls} calls / {cand} cand", 12, 500, muted, anchor="middle"))

callout_x, callout_y, callout_w, callout_h = x0 + 520, y0 + 116, 150, 132
svg.append(rect(callout_x, callout_y, callout_w, callout_h, "#f8fafc", "#e4e7ec", 8))
svg.append(text(callout_x + 16, callout_y + 30, "640 -> 960", 17, 800, ink))
svg.append(text(callout_x + 16, callout_y + 62, "预算 +50.3%", 15, 750, orange))
svg.append(text(callout_x + 16, callout_y + 91, "候选 +26.1%", 15, 750, blue))
svg.append(text(callout_x + 16, callout_y + 119, "best -0.0100", 15, 750, red))


# Dimension comparison
x1, y1, w1, h1 = 810, 360, 720, 340
svg.append(rect(x1, y1, w1, h1, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x1 + 24, y1 + 42, "维度变化：960 相对 640/mini4", 24, 850, ink))
svg.append(text(x1 + 24, y1 + 72, "风险分类、可执行性和无幻觉变强；测试覆盖与安全可靠性回落", 16, 500, muted))

dims = [
    ("requirement_alignment", 0.94375, 0.94375),
    ("evidence_quality", 0.90625, 0.90625),
    ("risk_classification", 0.93125, 0.96875),
    ("test_coverage_check", 0.75625, 0.65),
    ("security_reliability_check", 0.85625, 0.8375),
    ("actionability", 0.94375, 0.96875),
    ("no_hallucination", 0.9875, 1.0),
]
base_x, base_y, scale = x1 + 500, y1 + 118, 620
for d in [-0.12, -0.06, 0, 0.06]:
    xx = base_x + d * scale
    svg.append(line(xx, base_y - 20, xx, base_y + len(dims) * 30, grid if d else "#94a3b8", 1.4 if d == 0 else 1))
    svg.append(text(xx, base_y - 29, f"{d:+.2f}", 11, 500, "#98a2b3", anchor="middle"))

for i, (name, old, new) in enumerate(dims):
    yy = base_y + i * 30
    delta = new - old
    color = green if delta >= 0 else red
    svg.append(line(base_x, yy, base_x + delta * scale, yy, color, 8, "stroke-linecap='round'"))
    svg.append(text(x1 + 24, yy + 5, name, 14, 650, "#344054", extra="class='mono'"))
    svg.append(text(x1 + w1 - 24, yy + 5, f"{delta:+.4f}", 14, 800, color, anchor="end"))


# Search curve
x2, y2, w2, h2 = 70, 740, 780, 250
svg.append(rect(x2, y2, w2, h2, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x2 + 24, y2 + 42, "960 搜索过程：后半段继续探索，Iteration 54 小幅刷新", 23, 850, ink))
svg.append(text(x2 + 24, y2 + 70, "best-so-far 从 0.7325 到 0.8853；Iteration 13 后长时间平台化", 15, 500, muted))

points = [
    (0, 0.73246875),
    (1, 0.77125),
    (2, 0.7855375),
    (3, 0.7928125),
    (6, 0.808075),
    (8, 0.8533625),
    (12, 0.8553125),
    (13, 0.88234375),
    (54, 0.8853125),
    (66, 0.8853125),
]
cx, cy, cw, ch = x2 + 72, y2 + 105, 650, 95
min_y, max_y = 0.72, 0.90
def sx(it):
    return cx + cw * (it / 66)

def sy(sc):
    return cy + ch * (1 - (sc - min_y) / (max_y - min_y))

for sc in [0.75, 0.80, 0.85, 0.90]:
    yy = sy(sc)
    svg.append(line(cx, yy, cx + cw, yy, grid, 1))
    svg.append(text(cx - 12, yy + 5, f"{sc:.2f}", 12, 500, "#98a2b3", anchor="end"))
for it in [0, 13, 27, 40, 54, 66]:
    xx = sx(it)
    svg.append(line(xx, cy, xx, cy + ch, "#f1f5f9", 1))
    svg.append(text(xx, cy + ch + 28, str(it), 12, 500, "#98a2b3", anchor="middle"))
curve = "M " + " L ".join(f"{sx(i):.1f} {sy(s):.1f}" for i, s in points)
svg.append(path(curve, blue, 4))
for it, sc in points:
    r = 6 if it in [13, 54] else 4
    svg.append(circle(sx(it), sy(sc), r, blue))
svg.append(text(sx(13), sy(0.88234375) - 16, "0.8823", 13, 800, blue, anchor="middle"))
svg.append(text(sx(54), sy(0.8853125) - 16, "0.8853", 13, 800, blue, anchor="middle"))
svg.append(text(cx + cw / 2, cy + ch + 55, "Iteration", 13, 700, muted, anchor="middle"))


# Path and Pareto
x3, y3, w3, h3 = 890, 740, 640, 250
svg.append(rect(x3, y3, w3, h3, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x3 + 24, y3 + 42, "最佳路径与 Pareto 信号", 23, 850, ink))
svg.append(text(x3 + 24, y3 + 70, "最佳路径更长，但局部前沿没有合成更高全局 best", 15, 500, muted))

route = [("0", "0.7325"), ("4", "0.8081"), ("6", "0.8534"), ("7", "0.8553"), ("20", "0.8597"), ("24", "0.8853")]
start_x, route_y, gap = x3 + 74, y3 + 125, 96
for i, (prog, score) in enumerate(route):
    xx = start_x + i * gap
    stroke = green if prog == "24" else "#94a3b8"
    svg.append(rect(xx - 38, route_y - 26, 76, 52, "#f8fafc", stroke, 22))
    svg.append(text(xx, route_y - 3, f"p{prog}", 15, 850, ink, anchor="middle"))
    svg.append(text(xx, route_y + 17, score, 12, 700, green if prog == "24" else muted, anchor="middle"))
    if i < len(route) - 1:
        svg.append(arrow(xx + 40, route_y, xx + gap - 42, route_y, "#94a3b8", 2))

svg.append(text(x3 + 24, y3 + 190, "Candidate tree 前沿：p7 / p11 / p20 / p23 / p27 / p28", 15, 600, "#475467"))
svg.append(text(x3 + 24, y3 + 218, "p28 的安全可靠性最高 0.9004，但综合分 0.8828，未超过 p24。", 15, 600, "#475467"))


# Conclusion band
x4, y4, w4, h4 = 70, 1030, 1460, 200
svg.append(rect(x4, y4, w4, h4, "#111827", "none", 10, "filter='url(#shadow)'"))
svg.append(text(x4 + 28, y4 + 40, "综合结论", 25, 850, "#ffffff"))
conclusions = [
    "960/mini4 扩大了搜索空间：候选从 23 增至 29，最佳路径从 5 个节点变为 6 个节点。",
    "但全局 best 未超过 640/mini4：0.8953 -> 0.8853，说明单 Prompt 搜索进入收益平台。",
    "后续不宜只堆预算；应做分层 minibatch、强化 test/security 保留条件，或改进样本与 Grader。",
]
for i, c in enumerate(conclusions):
    svg.append(text(x4 + 28, y4 + 82 + i * 34, f"{i + 1}. {c}", 17, 500, "#e5e7eb"))

svg.append("</svg>")

svg_path = OUT / "gepa_960_budget_mini4_result.svg"
html_path = OUT / "gepa_960_budget_mini4_result.html"
md_path = OUT / "gepa_960_budget_mini4_report.md"

svg_path.write_text("\n".join(svg), encoding="utf-8")
html_path.write_text(
    f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>GEPA 960 预算 mini4 实验结果</title>
  <style>
    body {{ margin: 0; background: #f6f7fb; }}
    main {{ max-width: 1600px; margin: 0 auto; }}
    img {{ display: block; width: 100%; height: auto; }}
  </style>
</head>
<body>
  <main>
    <img src="./gepa_960_budget_mini4_result.svg" alt="GEPA 960 预算 mini4 实验结果图" />
  </main>
</body>
</html>
""",
    encoding="utf-8",
)

report = """# GEPA 960 预算 mini4 实验结果

运行目录：`outputs/【960次预算 mini4】real_gepa_software_qms_20260611T072126Z`

样本配置：

- total = 104, train = 88, validation = 16
- 样本文件 = `outputs/software_qms_gepa_samples_balanced_val2_tagged.jsonl`
- 候选模式 = `prompt`
- 优化组件 = `system_prompt`
- minibatch = 4
- Grader = hybrid / LLM-as-judge 语义评分

核心结果：

```json
{
  "best_idx": 24,
  "best_validation_score": 0.8853125,
  "num_candidates": 29,
  "total_metric_calls": 965,
  "candidate_mode": "prompt",
  "components_to_update": ["system_prompt"]
}
```

相对 640 预算 mini4：

- 预算消耗：642 -> 965，增加 323 calls，约 +50.3%
- 候选数量：23 -> 29，增加 6 个，约 +26.1%
- 最佳验证分：0.8953125 -> 0.8853125，下降 0.0100
- 最佳路径：`0 -> 1 -> 6 -> 10 -> 13` 变为 `0 -> 4 -> 6 -> 7 -> 20 -> 24`

最佳维度分数：

```json
{
  "requirement_alignment": 0.9437500000000002,
  "evidence_quality": 0.90625,
  "risk_classification": 0.9687500000000001,
  "test_coverage_check": 0.65,
  "security_reliability_check": 0.8375000000000001,
  "actionability": 0.9687500000000001,
  "no_hallucination": 1.0
}
```

本轮实验的关键信号是：预算提升到 960 后，GEPA 的搜索空间确实扩大了，候选数量从 640/mini4 的 23 个增加到 29 个，最佳路径也从 5 个节点拉长到 6 个节点，并在 Iteration 54 才由 program 24 小幅刷新 best。但更高预算没有带来更高全局最优分，最终 best_validation_score 为 0.8853125，低于 640/mini4 的 0.8953125。

从维度看，960/mini4 相比 640/mini4 提升了 risk_classification、actionability 和 no_hallucination，但 test_coverage_check 从 0.75625 回落到 0.65，security_reliability_check 从 0.85625 回落到 0.8375。也就是说，新增预算探索到了更规范、更稳的候选，但没有保住 640/mini4 在测试覆盖和安全可靠性上的最强优势。

Candidate tree 的前沿显示，program 7、11、20、23、27、28 仍有局部样本优势，其中 program 28 的 security_reliability_check 达到 0.9004375，但综合分只有 0.88278125，未超过 program 24。这说明后半段搜索产生了有价值的局部前沿，但这些局部优势没有合成为新的全局最佳。

结论：960/mini4 说明单纯增加预算已经开始进入平台期。下一步不宜继续只堆预算，而应优先做分层 minibatch，确保每轮训练小批量固定覆盖 hard、test_coverage 和 security 样本；同时把测试覆盖和安全可靠性作为候选保留条件，或进一步改进样本与 Grader。
"""
md_path.write_text(report, encoding="utf-8")

print(svg_path)
print(html_path)
print(md_path)

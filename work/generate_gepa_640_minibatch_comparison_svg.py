from html import escape
from pathlib import Path


OUT = Path("/Users/macbookair/Documents/Codex/2026-06-11/gepa-aipass/outputs")
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1600, 1180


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


def arrow(x1, y1, x2, y2, stroke="#475467", width=2.4):
    return line(x1, y1, x2, y2, stroke, width, "marker-end='url(#arrow)'")


def pill(x, y, label, fill, color="#172033", w=150):
    return "\n".join(
        [
            rect(x, y, w, 34, fill, "none", 17),
            text(x + w / 2, y + 23, label, 15, 700, color, anchor="middle"),
        ]
    )


def card(x, y, w, h, title, value, sub, color):
    return "\n".join(
        [
            rect(x, y, w, h, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"),
            text(x + 22, y + 34, title, 18, 750, "#344054"),
            text(x + 22, y + 78, value, 30, 850, color),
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
svg.append(text(70, 72, "640 预算 minibatch 对照实验综合结论", 38, 850, ink))
svg.append(text(70, 114, "相同 tagged 样本集、相同 seed=2、相同 prompt-only / system_prompt；唯一变量是 reflection-minibatch-size", 21, 500, muted))
svg.append(pill(70, 140, "minibatch=4", "#dbeafe", "#1d4ed8", 140))
svg.append(pill(225, 140, "minibatch=6", "#dcfce7", "#047857", 140))
svg.append(pill(380, 140, "预算约 640", "#fef3c7", "#b45309", 130))
svg.append(pill(525, 140, "验证集 16", "#ede9fe", "#6d28d9", 120))


# Metric cards
cards = [
    ("最佳验证分", "0.8953 vs 0.8541", "minibatch=4 领先 0.0413", green),
    ("候选数量", "23 vs 20", "minibatch=6 少 3 个候选", blue),
    ("metric calls", "642 vs 650", "预算消耗基本一致", orange),
    ("最佳候选", "program 13 vs 12", "搜索主线发生切换", purple),
]
for i, c in enumerate(cards):
    svg.append(card(70 + i * 370, 200, 340, 130, *c))


# Core comparison panel
x0, y0, w0, h0 = 70, 370, 690, 360
svg.append(rect(x0, y0, w0, h0, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x0 + 24, y0 + 42, "核心结果：更大 minibatch 没有换来更高综合分", 24, 850, ink))
svg.append(text(x0 + 24, y0 + 72, "minibatch=6 更严格，但在 640 预算下压缩了候选探索空间", 16, 500, muted))

metrics = [
    ("best_validation_score", 0.8953125, 0.8540625, "score"),
    ("num_candidates", 23, 20, "count"),
    ("metric_calls", 642, 650, "calls"),
]

bar_x, bar_y, bar_w = x0 + 250, y0 + 120, 240
value_x = x0 + 520
delta_x = x0 + w0 - 24
row_h = 75
max_values = {"score": 1.0, "count": 25, "calls": 700}
for i, (name, m4, m6, kind) in enumerate(metrics):
    y = bar_y + i * row_h
    svg.append(text(x0 + 24, y + 22, name, 16, 700, "#344054", extra="class='mono'"))
    svg.append(rect(bar_x, y, bar_w * (m4 / max_values[kind]), 16, "#bfdbfe", "none", 4))
    svg.append(rect(bar_x, y + 26, bar_w * (m6 / max_values[kind]), 16, "#86efac", "none", 4))
    if kind == "score":
        label4, label6 = f"{m4:.4f}", f"{m6:.4f}"
        delta = f"{m6 - m4:+.4f}"
    else:
        label4, label6 = str(m4), str(m6)
        delta = f"{m6 - m4:+.0f}"
    svg.append(text(value_x, y + 14, label4, 13, 700, blue))
    svg.append(text(value_x, y + 40, label6, 13, 700, green))
    svg.append(text(delta_x, y + 40, delta, 13, 800, red if m6 < m4 else green, anchor="end"))

svg.append(rect(x0 + 24, y0 + h0 - 42, 18, 10, "#bfdbfe", "none", 3))
svg.append(text(x0 + 50, y0 + h0 - 33, "640 / minibatch=4", 14, 500, muted))
svg.append(rect(x0 + 220, y0 + h0 - 42, 18, 10, "#86efac", "none", 3))
svg.append(text(x0 + 246, y0 + h0 - 33, "640 / minibatch=6", 14, 500, muted))


# Dimension comparison panel
x1, y1, w1, h1 = 800, 370, 730, 360
svg.append(rect(x1, y1, w1, h1, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x1 + 24, y1 + 42, "维度结构：通用质量更强，关键风险维度变弱", 24, 850, ink))
svg.append(text(x1 + 24, y1 + 72, "综合分下降主要来自 test_coverage_check 与 security_reliability_check", 16, 500, muted))

dims = [
    ("requirement_alignment", 0.9438, 0.9625),
    ("evidence_quality", 0.9063, 0.9438),
    ("risk_classification", 0.9313, 0.9750),
    ("test_coverage_check", 0.7563, 0.4813),
    ("security_reliability_check", 0.8563, 0.7188),
    ("actionability", 0.9438, 0.9656),
    ("no_hallucination", 0.9875, 1.0000),
]
base_x = x1 + 520
base_y = y1 + 112
scale = 380
for d in [-0.30, -0.15, 0, 0.15]:
    xx = base_x + d * scale
    svg.append(line(xx, base_y - 18, xx, base_y + 7 * 32, grid if d != 0 else "#94a3b8", 1.4 if d == 0 else 1))
    svg.append(text(xx, base_y - 27, f"{d:+.2f}", 11, 500, "#98a2b3", anchor="middle"))

for i, (name, m4, m6) in enumerate(dims):
    y = base_y + i * 32
    delta = m6 - m4
    x_end = base_x + delta * scale
    color = green if delta >= 0 else red
    svg.append(line(base_x, y, x_end, y, color, 8, "stroke-linecap='round'"))
    svg.append(text(x1 + 24, y + 5, name, 14, 650, "#344054", extra="class='mono'"))
    svg.append(text(x1 + w1 - 26, y + 5, f"{delta:+.4f}", 14, 800, color, anchor="end"))


# Search route panel
x2, y2, w2, h2 = 70, 770, 1460, 165
svg.append(rect(x2, y2, w2, h2, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x2 + 24, y2 + 40, "搜索主线：minibatch 调整改变早期父代选择，后续候选树随之分叉", 24, 850, ink))

route1 = [("0", "0.7441"), ("1", "0.8313"), ("6", "0.8147"), ("10", "0.8350"), ("13", "0.8953")]
route2 = [("0", "0.7627"), ("4", "0.8146"), ("7", "0.8416"), ("11", "0.8431"), ("12", "0.8541")]

def draw_route(y, label, route, color):
    svg.append(text(x2 + 30, y + 8, label, 16, 800, color))
    start_x = x2 + 260
    gap = 210
    for i, (prog, score) in enumerate(route):
        cx = start_x + i * gap
        svg.append(rect(cx - 54, y - 22, 108, 48, "#f8fafc", color, 24))
        svg.append(text(cx, y - 2, f"program {prog}", 14, 800, ink, anchor="middle"))
        svg.append(text(cx, y + 18, score, 13, 700, color, anchor="middle"))
        if i < len(route) - 1:
            svg.append(arrow(cx + 58, y + 2, cx + gap - 62, y + 2, "#94a3b8", 2))

draw_route(y2 + 88, "minibatch=4", route1, blue)
draw_route(y2 + 138, "minibatch=6", route2, green)


# Conclusion band
x3, y3, w3, h3 = 70, 975, 1460, 135
svg.append(rect(x3, y3, w3, h3, "#111827", "none", 10, "filter='url(#shadow)'"))
svg.append(text(x3 + 28, y3 + 40, "综合判断", 25, 850, "#ffffff"))
conclusions = [
    "当前任务下，minibatch=4 更适合开放探索：候选更多，能找到测试覆盖和安全可靠性更强的高价值分支。",
    "minibatch=6 更稳、更规范，但在 640 预算内偏向通用审查能力，牺牲了关键风险维度，适合后期复核或精炼。",
    "下一步优先跑 960 / minibatch=4，并引入分层 minibatch：固定覆盖 hard、test_coverage 与 security 样本。",
]
for i, c in enumerate(conclusions):
    svg.append(text(x3 + 28, y3 + 74 + i * 28, f"{i + 1}. {c}", 17, 500, "#e5e7eb"))

svg.append("</svg>")

svg_path = OUT / "gepa_640_minibatch_comparison.svg"
html_path = OUT / "gepa_640_minibatch_comparison.html"
md_path = OUT / "gepa_640_minibatch_comparison_conclusion.md"

svg_path.write_text("\n".join(svg), encoding="utf-8")
html_path.write_text(
    f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>640 预算 minibatch 对照实验综合结论</title>
  <style>
    body {{ margin: 0; background: #f6f7fb; }}
    main {{ max-width: 1600px; margin: 0 auto; }}
    img {{ display: block; width: 100%; height: auto; }}
  </style>
</head>
<body>
  <main>
    <img src="./gepa_640_minibatch_comparison.svg" alt="640 预算 minibatch 对照实验综合结论图" />
  </main>
</body>
</html>
""",
    encoding="utf-8",
)

paragraph = (
    "两轮 640 预算实验说明，minibatch 大小会显著改变 GEPA 的搜索路线。"
    "在相同 tagged 样本集、相同 seed、相同验证集和相同 prompt-only 优化设置下，"
    "minibatch=4 生成了更多候选，并取得更高的最佳验证分 0.8953；"
    "minibatch=6 虽然在需求对齐、证据质量、风险分类、可执行性和无幻觉等通用维度上更强，"
    "但 test_coverage_check 从 0.7563 降到 0.4813，security_reliability_check 从 0.8563 降到 0.7188，"
    "导致综合分回落到 0.8541。当前阶段更适合把 minibatch=4 作为开放探索配置，"
    "把 minibatch=6 用于后期复核或稳定性验证；下一步应优先尝试 960 预算 / minibatch=4，"
    "并引入分层 minibatch，确保每轮都覆盖 hard、test_coverage 和 security 样本。"
)
md_path.write_text("# 640 预算 minibatch 对照实验综合结论\n\n" + paragraph + "\n", encoding="utf-8")

print(svg_path)
print(html_path)
print(md_path)

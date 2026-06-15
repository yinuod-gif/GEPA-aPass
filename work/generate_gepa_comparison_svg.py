from html import escape
from pathlib import Path


OUT = Path("/Users/macbookair/Documents/Codex/2026-06-11/gepa-aipass/outputs")
OUT.mkdir(parents=True, exist_ok=True)


W, H = 1600, 1200


def text(x, y, value, size=24, weight=400, fill="#172033", anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(str(value))}</text>'
    )


def rect(x, y, w, h, fill, stroke="none", rx=8, extra=""):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" {extra}/>'
    )


def line(x1, y1, x2, y2, stroke="#9aa4b2", width=2, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def circle(cx, cy, r, fill, stroke="white", sw=2):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def path(d, stroke, width=3, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def wrap_lines(s, limit):
    words = s.split()
    lines = []
    cur = ""
    for word in words:
        nxt = word if not cur else f"{cur} {word}"
        if len(nxt) <= limit:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


blue = "#2563eb"
green = "#059669"
amber = "#d97706"
red = "#dc2626"
ink = "#172033"
muted = "#667085"
grid = "#e5e7eb"
panel = "#ffffff"
bg = "#f6f7fb"


svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    "<defs>",
    "<filter id='shadow' x='-20%' y='-20%' width='140%' height='140%'>",
    "<feDropShadow dx='0' dy='8' stdDeviation='10' flood-color='#111827' flood-opacity='0.08'/>",
    "</filter>",
    "<linearGradient id='scoreGrad' x1='0' y1='0' x2='1' y2='0'>",
    "<stop offset='0%' stop-color='#2563eb'/>",
    "<stop offset='100%' stop-color='#059669'/>",
    "</linearGradient>",
    "</defs>",
    f"<style>text {{ font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif; }} .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}</style>",
    rect(0, 0, W, H, bg, rx=0),
]


# Header
svg.append(text(70, 76, "两轮 tagged GEPA Prompt 优化实验对比", 38, 800, ink))
svg.append(
    text(
        70,
        118,
        "相同样本集、相同优化目标、约 320 预算；观察不同搜索路线对最终 Prompt 质量的影响",
        22,
        400,
        muted,
    )
)
svg.append(
    text(
        70,
        153,
        "样本 104 条 | 训练 88 条 | 验证 16 条 | 候选模式 prompt | 组件 system_prompt | Grader hybrid / LLM-as-judge",
        18,
        500,
        "#475467",
    )
)


# Metric cards
cards = [
    ("最佳验证分", "0.7397", "0.8409", "+13.7%", green),
    ("初始验证分", "0.6816", "0.7437", "+0.0622", blue),
    ("预算消耗", "322", "320", "基本一致", amber),
    ("最佳候选", "program 8", "program 5", "路线不同", "#7c3aed"),
]
card_x, card_y, card_w, card_h, gap = 70, 190, 350, 132, 20
for i, (title, v1, v2, delta, color) in enumerate(cards):
    x = card_x + i * (card_w + gap)
    svg.append(rect(x, card_y, card_w, card_h, panel, "#e5e7eb", 8, "filter='url(#shadow)'"))
    svg.append(text(x + 24, card_y + 34, title, 19, 700, ink))
    svg.append(text(x + 24, card_y + 76, f"第一次 {v1}", 22, 600, "#475467"))
    svg.append(text(x + 24, card_y + 111, f"第二次 {v2}", 26, 800, color))
    svg.append(text(x + card_w - 24, card_y + 111, delta, 20, 800, color, anchor="end"))


# Dimension bar chart
x0, y0, w0, h0 = 70, 360, 760, 520
svg.append(rect(x0, y0, w0, h0, panel, "#e5e7eb", 8, "filter='url(#shadow)'"))
svg.append(text(x0 + 24, y0 + 42, "7 个评分维度全部提升", 25, 800, ink))
svg.append(text(x0 + 24, y0 + 72, "第二次实验在安全可靠性、测试覆盖和证据质量上提升最明显", 17, 400, muted))

dims = [
    ("requirement_alignment", 0.8500, 0.9000),
    ("evidence_quality", 0.8063, 0.9063),
    ("risk_classification", 0.8500, 0.9313),
    ("test_coverage_check", 0.3500, 0.5125),
    ("security_reliability_check", 0.6000, 0.7875),
    ("actionability", 0.9000, 0.9563),
    ("no_hallucination", 0.9688, 0.9875),
]
plot_x, plot_y = x0 + 270, y0 + 105
plot_w, row_h = 300, 54
delta_x = x0 + w0 - 28
for t in [0.25, 0.5, 0.75, 1.0]:
    tx = plot_x + plot_w * t
    svg.append(line(tx, plot_y - 18, tx, plot_y + row_h * len(dims) - 10, grid, 1))
    svg.append(text(tx, plot_y - 28, f"{t:.2f}", 12, 500, "#98a2b3", anchor="middle"))

for i, (name, first, second) in enumerate(dims):
    y = plot_y + i * row_h
    svg.append(text(x0 + 24, y + 20, name, 15, 600, "#344054", extra="class='mono'"))
    svg.append(rect(plot_x, y + 2, plot_w * first, 13, "#bfdbfe", rx=4))
    svg.append(rect(plot_x, y + 20, plot_w * second, 13, "#86efac", rx=4))
    svg.append(text(delta_x, y + 30, f"+{second - first:.4f}", 15, 800, green, anchor="end"))

legend_y = y0 + h0 - 30
svg.append(rect(x0 + 24, legend_y - 12, 18, 10, "#bfdbfe", rx=3))
svg.append(text(x0 + 50, legend_y - 3, "第一次 tagged", 14, 500, muted))
svg.append(rect(x0 + 180, legend_y - 12, 18, 10, "#86efac", rx=3))
svg.append(text(x0 + 206, legend_y - 3, "第二次 tagged", 14, 500, muted))


# Search path chart
x1, y1, w1, h1 = 870, 360, 660, 330
svg.append(rect(x1, y1, w1, h1, panel, "#e5e7eb", 8, "filter='url(#shadow)'"))
svg.append(text(x1 + 24, y1 + 42, "搜索过程：第二次早期快速找到强候选", 24, 800, ink))
svg.append(text(x1 + 24, y1 + 72, "展示 best-so-far 关键节点；第一次 Iteration 1 刷新未提供具体分数", 16, 400, muted))

svg.append(rect(x1 + 24, y1 + 92, 18, 10, blue, rx=3))
svg.append(text(x1 + 50, y1 + 102, "第一次", 14, 600, muted))
svg.append(rect(x1 + 124, y1 + 92, 18, 10, green, rx=3))
svg.append(text(x1 + 150, y1 + 102, "第二次", 14, 600, muted))

chart_x, chart_y, chart_w, chart_h = x1 + 76, y1 + 125, 520, 150
min_s, max_s = 0.65, 0.86


def sx(iteration):
    return chart_x + chart_w * (iteration / 11)


def sy(score):
    return chart_y + chart_h * (1 - (score - min_s) / (max_s - min_s))


for score in [0.70, 0.75, 0.80, 0.85]:
    y = sy(score)
    svg.append(line(chart_x, y, chart_x + chart_w, y, grid, 1))
    svg.append(text(chart_x - 12, y + 5, f"{score:.2f}", 13, 500, "#98a2b3", anchor="end"))
for it in [0, 2, 4, 6, 8, 10]:
    x = sx(it)
    svg.append(line(x, chart_y, x, chart_y + chart_h, "#f1f5f9", 1))
    svg.append(text(x, chart_y + chart_h + 28, str(it), 13, 500, "#98a2b3", anchor="middle"))

first_points = [(0, 0.6816), (11, 0.7397)]
second_points = [(0, 0.7437), (1, 0.7684), (2, 0.8359), (6, 0.8409)]

first_d = "M " + " L ".join(f"{sx(i):.1f} {sy(s):.1f}" for i, s in first_points)
second_d = "M " + " L ".join(f"{sx(i):.1f} {sy(s):.1f}" for i, s in second_points)
svg.append(path(first_d, blue, 4))
svg.append(path(second_d, green, 4))
for i, s in first_points:
    svg.append(circle(sx(i), sy(s), 6, blue))
    svg.append(text(sx(i), sy(s) - 14, f"{s:.4f}", 13, 700, blue, anchor="middle"))
for i, s in second_points:
    svg.append(circle(sx(i), sy(s), 6, green))
    svg.append(text(sx(i), sy(s) - 14, f"{s:.4f}", 13, 700, green, anchor="middle"))

svg.append(text(chart_x + chart_w / 2, chart_y + chart_h + 58, "Iteration", 14, 700, muted, anchor="middle"))
svg.append(text(chart_x - 48, chart_y - 10, "Best validation score", 13, 700, muted))


# Pareto and interpretation panel
x2, y2, w2, h2 = 870, 720, 660, 160
svg.append(rect(x2, y2, w2, h2, panel, "#e5e7eb", 8, "filter='url(#shadow)'"))
svg.append(text(x2 + 24, y2 + 42, "Pareto 结果解读", 24, 800, ink))
pareto_lines = [
    "后期候选未刷新全局 best，并不代表无价值。",
    "例如 Iteration 18 小批量分数 3.325 → 3.485，但完整验证为 0.7716。",
    "这类候选可能在部分样本或维度上有局部优势，会被保留作为后续变异起点。",
]
for i, value in enumerate(pareto_lines):
    svg.append(text(x2 + 24, y2 + 78 + i * 26, value, 17, 500, "#344054"))


# Bottom conclusion band
x3, y3, w3, h3 = 70, 925, 1460, 205
svg.append(rect(x3, y3, w3, h3, "#111827", "none", 8, "filter='url(#shadow)'"))
svg.append(text(x3 + 28, y3 + 42, "当前结论", 25, 800, "#ffffff"))
conclusions = [
    "第二次 tagged 实验可作为当前 prompt-only 新基准：best_validation_score = 0.8409375。",
    "搜索路线影响显著；后续实验建议固定 seed 对照，并保留多 seed 复跑。",
    "test_coverage_check 仍是最低维度，下一轮继续围绕测试覆盖约束做 targeted optimization。",
]
for i, value in enumerate(conclusions):
    svg.append(text(x3 + 28, y3 + 84 + i * 42, f"{i + 1}. {value}", 18, 500, "#e5e7eb"))

svg.append("</svg>")

svg_path = OUT / "gepa_tagged_experiment_comparison.svg"
svg_path.write_text("\n".join(svg), encoding="utf-8")

html_path = OUT / "gepa_tagged_experiment_comparison.html"
html_path.write_text(
    f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>GEPA tagged 实验对比</title>
  <style>
    body {{
      margin: 0;
      background: #f6f7fb;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", Arial, sans-serif;
    }}
    main {{
      max-width: 1600px;
      margin: 0 auto;
    }}
    img {{
      display: block;
      width: 100%;
      height: auto;
    }}
  </style>
</head>
<body>
  <main>
    <img src="./gepa_tagged_experiment_comparison.svg" alt="两轮 tagged GEPA Prompt 优化实验对比图" />
  </main>
</body>
</html>
""",
    encoding="utf-8",
)

print(svg_path)
print(html_path)

from html import escape
from pathlib import Path


OUT = Path("/Users/macbookair/Documents/Codex/2026-06-11/gepa-aipass/outputs")
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1600, 1240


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


def path(d, stroke="#475467", width=2.4, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def wrapped_text(x, y, lines, size=16, weight=500, fill="#475467", line_h=23, anchor="start"):
    parts = []
    for i, item in enumerate(lines):
        parts.append(text(x, y + i * line_h, item, size, weight, fill, anchor=anchor))
    return "\n".join(parts)


def card(x, y, w, h, title, lines, accent="#2563eb", fill="#ffffff"):
    return "\n".join(
        [
            rect(x, y, w, h, fill, "#e4e7ec", 8, "filter='url(#shadow)'"),
            rect(x, y, 7, h, accent, "none", 8),
            text(x + 24, y + 36, title, 20, 850, "#172033"),
            wrapped_text(x + 24, y + 68, lines, 15, 500, "#475467", 23),
        ]
    )


blue = "#2563eb"
green = "#059669"
orange = "#f97316"
purple = "#7c3aed"
red = "#dc2626"
teal = "#0f766e"
ink = "#172033"
muted = "#667085"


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
svg.append(text(70, 72, "GEPA 多组件综合优化方案", 38, 850, ink))
svg.append(text(70, 114, "从单一 system_prompt 搜索，升级为可上线、可回滚、可归因的 Agent Bundle 搜索", 22, 500, muted))
svg.append(text(70, 150, "核心原则：先开放短板组件，再扩大到路由、证据、模板和发布阈门", 17, 650, "#475467"))


# Top comparison
svg.append(card(
    70,
    190,
    430,
    160,
    "当前：Prompt-only",
    [
        "candidate_mode = prompt",
        "components_to_update = [system_prompt]",
        "收益平台已出现：960 预算未超过 640/mini4",
    ],
    blue,
))

svg.append(card(
    585,
    190,
    430,
    160,
    "目标：Multi-component Bundle",
    [
        "一次候选对应一份版本化配置",
        "Prompt、检查清单、路由、证据策略一起评估",
        "上线覆盖的是 bundle，不只是一段文本",
    ],
    green,
))

svg.append(card(
    1100,
    190,
    430,
    160,
    "治理：质量阀门",
    [
        "固定验证集 + 固定 Grader",
        "重点维度不得明显回退",
        "通过灰度后再覆盖默认版本",
    ],
    orange,
))

svg.append(path("M 505 270 C 535 270, 550 270, 580 270", "#475467", 2.6, extra="marker-end='url(#arrow)'"))
svg.append(path("M 1020 270 C 1050 270, 1065 270, 1095 270", "#475467", 2.6, extra="marker-end='url(#arrow)'"))


# Component panel
x0, y0, w0, h0 = 70, 400, 1460, 360
svg.append(rect(x0, y0, w0, h0, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x0 + 28, y0 + 44, "多组件优化面", 26, 850, ink))
svg.append(text(x0 + 28, y0 + 76, "第一阶段只开放最能补短板的组件，避免搜索空间过大导致归因困难", 16, 500, muted))

components = [
    ("system_prompt", "全局角色与质量标准", "继续保留", blue),
    ("test_coverage_checklist", "专门补测试覆盖短板", "优先开放", red),
    ("security_reliability_checklist", "专门补安全可靠性", "优先开放", orange),
    ("evidence_extraction_prompt", "约束证据引用与来源", "第二阶段", purple),
    ("artifact_router_prompt", "按成果物类型选择检查路径", "第二阶段", teal),
    ("risk_focus_policy", "把标签转成风险检查重点", "第二阶段", green),
    ("output_schema_template", "稳定输出结构和可执行性", "第三阶段", "#475467"),
    ("grader_rubric", "只做离线校准，不直接同轮上线", "谨慎固定", "#111827"),
]

grid_x, grid_y = x0 + 28, y0 + 110
cell_w, cell_h = 340, 92
for i, (name, desc, stage, color) in enumerate(components):
    col = i % 4
    row = i // 4
    x = grid_x + col * 358
    y = grid_y + row * 115
    svg.append(rect(x, y, cell_w, cell_h, "#f8fafc", "#e4e7ec", 8))
    svg.append(rect(x + 16, y + 18, 12, 56, color, "none", 6))
    svg.append(text(x + 44, y + 30, name, 14, 850, ink, extra="class='mono'"))
    svg.append(text(x + 44, y + 55, desc, 14, 500, "#475467"))
    svg.append(text(x + 44, y + 78, stage, 14, 750, color))


# Flow panel
x1, y1, w1, h1 = 70, 800, 1460, 270
svg.append(rect(x1, y1, w1, h1, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
svg.append(text(x1 + 28, y1 + 44, "离线优化闭环", 26, 850, ink))
svg.append(text(x1 + 28, y1 + 76, "每个候选都记录 changed_components，最终按 bundle 级别复核、灰度和回滚", 16, 500, muted))

steps = [
    ("样本沉淀", ["线上反馈", "人工标签", "失败样本"], blue),
    ("触发优化", ["样本阈值", "质量下滑", "定时任务"], orange),
    ("GEPA 变异", ["按组件改写", "保留 diff", "生成 bundle"], purple),
    ("完整验证", ["固定验证集", "固定 Grader", "分维度评分"], green),
    ("消融归因", ["组件单独替换", "确认收益来源", "过滤伪提升"], teal),
    ("灰度上线", ["版本注册", "小流量观察", "可一键回滚"], "#475467"),
]

step_w, step_h = 205, 118
start_x, step_y, gap = x1 + 34, y1 + 116, 31
for i, (title, lines, color) in enumerate(steps):
    x = start_x + i * (step_w + gap)
    svg.append(rect(x, step_y, step_w, step_h, "#f8fafc", "#e4e7ec", 8))
    svg.append(text(x + 18, step_y + 32, title, 18, 850, color))
    svg.append(wrapped_text(x + 18, step_y + 60, lines, 14, 500, "#475467", 22))
    if i < len(steps) - 1:
        x_a = x + step_w + 6
        x_b = x + step_w + gap - 9
        y_a = step_y + step_h / 2
        svg.append(path(f"M {x_a} {y_a} L {x_b} {y_a}", "#94a3b8", 2.2, extra="marker-end='url(#arrow)'"))


# Bottom conclusion
x2, y2, w2, h2 = 70, 1100, 1460, 100
svg.append(rect(x2, y2, w2, h2, "#111827", "none", 10, "filter='url(#shadow)'"))
svg.append(text(x2 + 28, y2 + 34, "落地建议", 22, 850, "#ffffff"))
svg.append(text(
    x2 + 150,
    y2 + 34,
    "先跑 system_prompt + 两个 checklist 的 640 预算实验；达标后再扩到 evidence/router/risk。",
    17,
    500,
    "#e5e7eb",
))
svg.append(text(
    x2 + 150,
    y2 + 61,
    "达标标准：超过 0.8953，且 test/security/no_hallucination 不回退。",
    17,
    500,
    "#e5e7eb",
))
svg.append(text(
    x2 + 150,
    y2 + 88,
    "上线对象改为 Agent Bundle；固定 Grader 复核，灰度通过后覆盖默认版本。",
    17,
    500,
    "#e5e7eb",
))

svg.append("</svg>")

svg_path = OUT / "gepa_multi_component_optimization_design.svg"
html_path = OUT / "gepa_multi_component_optimization_design.html"

svg_path.write_text("\n".join(svg), encoding="utf-8")
html_path.write_text(
    f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>GEPA 多组件综合优化方案</title>
  <style>
    body {{ margin: 0; background: #f6f7fb; }}
    main {{ max-width: {W}px; margin: 0 auto; }}
    img {{ display: block; width: 100%; height: auto; }}
  </style>
</head>
<body>
  <main>
    <img src="./gepa_multi_component_optimization_design.svg" alt="GEPA 多组件综合优化方案图" />
  </main>
</body>
</html>
""",
    encoding="utf-8",
)

print(svg_path)
print(html_path)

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


def elbow_arrow(points, stroke="#475467", width=2.4):
    pts = " ".join(f"{x},{y}" for x, y in points)
    return (
        f"<polyline points='{pts}' fill='none' stroke='{stroke}' "
        f"stroke-width='{width}' stroke-linejoin='round' stroke-linecap='round' "
        "marker-end='url(#arrow)'/>"
    )


def pill(x, y, label, fill, color="#172033", w=150):
    return "\n".join(
        [
            rect(x, y, w, 34, fill, "none", 17),
            text(x + w / 2, y + 23, label, 15, 700, color, anchor="middle"),
        ]
    )


def box(x, y, w, h, title, lines, accent="#2563eb", fill="#ffffff"):
    parts = [
        rect(x, y, w, h, fill, "#e4e7ec", 8, "filter='url(#shadow)'"),
        rect(x, y, 8, h, accent, "none", 8),
        text(x + 22, y + 35, title, 20, 800, "#172033"),
    ]
    yy = y + 66
    for item in lines:
        parts.append(text(x + 22, yy, item, 14, 500, "#475467"))
        yy += 24
    return "\n".join(parts)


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
svg.append(text(70, 72, "GEPA 优化器接入飞书 AIPaaS 计划", 38, 850, "#172033"))
svg.append(text(70, 114, "Skill 做触发与治理，GEPA 做离线优化，Prompt Registry 做版本发布与回滚", 22, 500, "#667085"))
svg.append(pill(70, 140, "离线优化", "#dbeafe", "#1d4ed8", 120))
svg.append(pill(205, 140, "质量门禁", "#dcfce7", "#047857", 120))
svg.append(pill(340, 140, "灰度上线", "#fef3c7", "#b45309", 120))
svg.append(pill(475, 140, "可回滚", "#ede9fe", "#6d28d9", 110))


# Lanes
lane_y, lane_h = 210, 580
lanes = [
    (70, lane_y, 300, lane_h, "飞书 AIPaaS 线上层", "#eff6ff"),
    (405, lane_y, 325, lane_h, "Skill / 控制面", "#f0fdf4"),
    (765, lane_y, 360, lane_h, "GEPA 离线优化面", "#fff7ed"),
    (1160, lane_y, 370, lane_h, "发布与治理面", "#f5f3ff"),
]
for x, y, w, h, title, fill in lanes:
    svg.append(rect(x, y, w, h, fill, "#d0d5dd", 12))
    svg.append(text(x + 20, y + 34, title, 20, 800, "#344054"))


# Online layer
svg.append(
    box(
        105,
        275,
        230,
        130,
        "AIPaaS 智能体",
        ["线上问答", "调用知识库/工具", "读取 Prompt"],
        "#2563eb",
    )
)
svg.append(
    box(
        105,
        465,
        230,
        135,
        "样本沉淀",
        ["对话日志", "反馈/人工修正", "失败/转人工"],
        "#2563eb",
    )
)
svg.append(
    box(
        105,
        650,
        230,
        115,
        "样本阈值",
        ["有效样本 >= 200", "失败样本 >= 50"],
        "#2563eb",
    )
)


# Skill layer
svg.append(
    box(
        445,
        275,
        245,
        150,
        "GEPA Skill",
        ["检查样本阈值", "启动优化任务", "查询任务状态", "审批/回滚"],
        "#059669",
    )
)
svg.append(
    box(
        445,
        490,
        245,
        125,
        "触发策略",
        ["样本阈值触发", "定时任务触发", "管理员手动触发"],
        "#059669",
    )
)
svg.append(
    box(
        445,
        675,
        245,
        90,
        "状态通知",
        ["飞书卡片回传"],
        "#059669",
    )
)


# GEPA layer
svg.append(
    box(
        805,
        260,
        280,
        145,
        "Dataset Builder",
        ["样本清洗/脱敏", "构造训练/验证集", "保留标签轨迹"],
        "#f97316",
    )
)
svg.append(
    box(
        805,
        455,
        280,
        155,
        "GEPA Optimizer",
        ["Prompt 搜索", "优化系统 Prompt", "反馈驱动变异", "生成候选"],
        "#f97316",
    )
)
svg.append(
    box(
        805,
        665,
        280,
        80,
        "优化报告",
        ["候选/维度分数/diff"],
        "#f97316",
    )
)


# Release layer
svg.append(
    box(
        1200,
        255,
        290,
        150,
        "Quality Gate",
        ["验证分 +3%", "回归/安全 100%", "成本/延迟达标"],
        "#7c3aed",
    )
)
svg.append(
    box(
        1200,
        455,
        290,
        125,
        "Prompt Registry",
        ["候选/灰度版本", "生产/回滚点", "保留 Prompt diff"],
        "#7c3aed",
    )
)
svg.append(
    box(
        1200,
        635,
        290,
        110,
        "Release Controller",
        ["5% 灰度到全量", "异常自动回滚", "线上指标监控"],
        "#7c3aed",
    )
)


# Arrows
svg.append(elbow_arrow([(335, 532), (390, 532), (390, 535), (445, 535)]))
svg.append(arrow(220, 600, 220, 650))
svg.append(elbow_arrow([(335, 696), (390, 696), (390, 555), (445, 555)]))
svg.append(elbow_arrow([(690, 350), (747, 350), (747, 332), (805, 332)]))
svg.append(arrow(945, 405, 945, 455))
svg.append(arrow(945, 610, 945, 665))
svg.append(elbow_arrow([(1085, 535), (1144, 535), (1144, 330), (1200, 330)]))
svg.append(arrow(1345, 405, 1345, 455))
svg.append(arrow(1345, 580, 1345, 635))
svg.append(elbow_arrow([(1200, 690), (1150, 690), (1150, 190), (220, 190), (220, 275)]))
svg.append(arrow(805, 710, 690, 710))
svg.append(text(710, 326, "启动离线任务", 14, 700, "#475467"))
svg.append(text(1112, 315, "候选 Prompt", 14, 700, "#475467"))
svg.append(text(610, 700, "状态/报告", 14, 700, "#475467"))
svg.append(text(525, 184, "上线版本回流", 14, 700, "#475467"))


# Guardrails band
svg.append(rect(70, 820, 1460, 105, "#111827", "none", 10, "filter='url(#shadow)'"))
svg.append(text(100, 858, "上线质量门禁", 24, 850, "#ffffff"))
guards = [
    "验证集提升 >= 3%",
    "核心回归 100%",
    "安全合规 100%",
    "幻觉率不升高",
    "成本延迟可控",
    "支持一键回滚",
]
gx = 100
for item in guards:
    svg.append(rect(gx, 880, 200, 30, "#243042", "none", 15))
    svg.append(text(gx + 100, 901, item, 15, 700, "#e5e7eb", anchor="middle"))
    gx += 220


# Roadmap
svg.append(text(70, 980, "分阶段接入路线", 28, 850, "#172033"))
steps = [
    ("阶段 1", "半自动闭环", ["Skill 触发优化", "GEPA 生成候选", "人工审核上线"], "#2563eb"),
    ("阶段 2", "自动灰度", ["质量门禁通过后 5% 灰度", "监控 24 小时", "达标自动全量"], "#059669"),
    ("阶段 3", "完整自优化", ["样本自动筛选", "多 seed 对照", "异常自动回滚"], "#7c3aed"),
]
sx = 70
for idx, (phase, title, lines, color) in enumerate(steps):
    svg.append(rect(sx, 1010, 430, 120, "#ffffff", "#e4e7ec", 8, "filter='url(#shadow)'"))
    svg.append(rect(sx, 1010, 82, 120, color, "none", 8))
    svg.append(text(sx + 41, 1072, phase, 18, 850, "#ffffff", anchor="middle"))
    svg.append(text(sx + 105, 1038, title, 20, 800, "#172033"))
    for line_idx, item in enumerate(lines):
        svg.append(text(sx + 105, 1064 + line_idx * 22, item, 15, 500, "#475467"))
    if idx < 2:
        svg.append(arrow(sx + 430, 1070, sx + 490, 1070))
    sx += 515

svg.append("</svg>")

svg_path = OUT / "gepa_aipass_integration_plan.svg"
html_path = OUT / "gepa_aipass_integration_plan.html"

svg_path.write_text("\n".join(svg), encoding="utf-8")
html_path.write_text(
    f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>GEPA 优化器接入飞书 AIPaaS 计划</title>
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
    <img src="./gepa_aipass_integration_plan.svg" alt="GEPA 优化器接入飞书 AIPaaS 计划图" />
  </main>
</body>
</html>
""",
    encoding="utf-8",
)

print(svg_path)
print(html_path)

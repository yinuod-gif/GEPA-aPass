# AIPaaS 多表测试数据导出到 Prompt 优化样本集方案

## 1. 总体思路

AIPaaS 里的测试数据如果分散在几个表里，不建议直接分别导出给 GEPA。正确做法是先做一层离线汇聚，把多表数据合并成一条一条标准样本，再导出为 `jsonl`。

目标输出：

```text
outputs/software_qms_gepa_samples_YYYYMMDD.jsonl
```

每一行是一条可训练、可验证、可评分的样本。

## 2. 推荐多表结构

如果你现在已经有表，可以按下面做字段映射；不需要完全同名。

### 表 A：测试用例主表

主键建议：`case_id`

| 字段 | 用途 |
|---|---|
| `case_id` | 样本唯一 ID |
| `artifact_type` | 成果物类型，如需求、设计、测试、发布、变更等 |
| `artifact_content` | 被检查的原始内容 |
| `context` | 背景、项目、系统、约束 |
| `difficulty` | easy / medium / hard |
| `risk_focus` | 风险方向 |
| `defect_type` | 缺陷类型 |
| `expected_findings` | 人工标注的期望问题点 |
| `split` | train / validation / test，可为空，离线脚本补齐 |

### 表 B：Agent 运行结果表

主键建议：`run_id`，外键：`case_id`

| 字段 | 用途 |
|---|---|
| `run_id` | 一次运行唯一 ID |
| `case_id` | 关联测试用例 |
| `prompt_version` | 运行时使用的 Prompt 或 Bundle 版本 |
| `model` | 使用模型 |
| `agent_output` | Agent 输出 |
| `created_at` | 运行时间 |

### 表 C：人工评审 / 标签表

主键建议：`review_id`，外键：`case_id` 或 `run_id`

| 字段 | 用途 |
|---|---|
| `review_id` | 评审唯一 ID |
| `case_id` | 关联测试用例 |
| `run_id` | 关联某次 Agent 输出，可选 |
| `review_status` | pass / fail / partial |
| `corrected_output` | 人工修订后的理想输出 |
| `review_comment` | 人工评语 |
| `requirement_alignment` | 维度分，可选 |
| `evidence_quality` | 维度分，可选 |
| `risk_classification` | 维度分，可选 |
| `test_coverage_check` | 维度分，可选 |
| `security_reliability_check` | 维度分，可选 |
| `actionability` | 维度分，可选 |
| `no_hallucination` | 维度分，可选 |

## 3. 标准 JSONL 输出格式

建议每条样本整理成下面结构：

```json
{
  "sample_id": "CASE-0001",
  "split": "train",
  "input": {
    "artifact_type": "test_plan",
    "artifact_content": "...",
    "context": "...",
    "difficulty": "hard",
    "risk_focus": ["test_coverage", "security"],
    "defect_type": ["missing_boundary_case", "missing_rollback_plan"]
  },
  "label": {
    "expected_findings": ["...", "..."],
    "corrected_output": "...",
    "review_comment": "..."
  },
  "baseline_output": {
    "prompt_version": "qms_prompt_v1",
    "agent_output": "..."
  },
  "scores": {
    "requirement_alignment": 0.9,
    "evidence_quality": 0.8,
    "risk_classification": 0.9,
    "test_coverage_check": 0.6,
    "security_reliability_check": 0.8,
    "actionability": 0.9,
    "no_hallucination": 1.0
  },
  "metadata": {
    "source": "feishu_aipaas",
    "case_id": "CASE-0001",
    "run_id": "RUN-0001",
    "exported_at": "2026-06-15"
  }
}
```

## 4. 导出方式

### 方式一：API 自动导出

适合后续做自动触发优化。

流程：

1. 在飞书开放平台给应用开通数据读取权限。
2. 用 `tenant_access_token` 调 AIPaaS 对象记录列表接口，分别拉取测试用例表、运行结果表、人工评审表。
3. 按 `case_id` 和 `run_id` 在离线脚本里 join。
4. 清洗空值、过滤无效样本、做 train / validation 切分。
5. 输出 `jsonl` 给 GEPA。

建议保留原始导出文件：

```text
exports/raw/cases_20260615.json
exports/raw/runs_20260615.json
exports/raw/reviews_20260615.json
exports/processed/software_qms_gepa_samples_20260615.jsonl
```

### 方式二：CSV 手动导出

适合第一轮验证。

流程：

1. 从 AIPaaS 或多维表格把几个表分别导出为 CSV。
2. 字段名统一到 `case_id`、`run_id`、`artifact_content` 等标准字段。
3. 用离线脚本合并为 JSONL。
4. 人工抽查 10 条，确认内容、标签、分数没有错位。

## 5. 合并规则

优先使用下面关系：

```text
cases.case_id = runs.case_id
runs.run_id = reviews.run_id
```

如果评审表没有 `run_id`，则退化为：

```text
cases.case_id = reviews.case_id
```

同一个 `case_id` 有多次运行时，建议只取：

- 当前线上 Prompt / Bundle 的最新一次输出；
- 或人工指定的 `is_baseline = true` 输出；
- 不要把同一个 case 的多次输出都当成独立训练样本，否则验证集会泄漏。

## 6. 训练集 / 验证集切分

不要随机切得太随意。推荐分层切分：

- 每个 `artifact_type` 至少保留 1 条 medium + 1 条 hard 到 validation。
- hard 样本不能全部留在 train。
- 同一个 `case_id` 不允许同时出现在 train 和 validation。
- 如果同一需求衍生出多个相似样本，整组只能进同一个 split。

你之前的格式可以继续沿用：

```text
total = 104
train = 88
validation = 16
每类成果物 = 11 train + 2 validation
验证集 = 每类 1 medium + 1 hard
```

## 7. 质量检查

导出后至少做 6 个检查：

1. `sample_id` 不重复。
2. `artifact_content` 非空。
3. `artifact_type`、`difficulty`、`risk_focus`、`defect_type` 非空。
4. `expected_findings` 或 `corrected_output` 至少有一个。
5. 维度分都在 0 到 1 之间。
6. validation 不和 train 共享 `case_id` 或近重复内容。

## 8. 给 GEPA 的输入建议

Prompt-only 优化时，GEPA 样本可以直接读取：

```text
input.artifact_type
input.artifact_content
input.context
input.difficulty
input.risk_focus
input.defect_type
label.expected_findings
label.corrected_output
scores.*
```

多组件优化时，额外建议保留：

```text
metadata.prompt_version
metadata.bundle_id
baseline_output.agent_output
label.review_comment
```

这些字段可以帮助 GEPA 判断问题来自总 Prompt、测试覆盖 checklist、安全可靠性 checklist，还是证据抽取策略。

## 9. 最小落地版本

第一轮不用接完整 API，先做这个最小闭环：

1. AIPaaS 三张表导出 CSV。
2. 用 `case_id/run_id` 合并。
3. 输出 100 条左右 JSONL。
4. 人工抽查 10 条。
5. 跑一轮 320 或 640 预算 GEPA。
6. 把最优 Prompt / Bundle 写回 Prompt Registry，而不是直接覆盖线上。

等这个闭环跑通，再改成定时 API 导出和自动触发优化。

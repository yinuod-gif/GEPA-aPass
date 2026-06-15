# AIPaaS 离线评测样本库跨表聚合设计

## 1. 核心定位

`离线评测样本库 / prompt_optimization_samples` 不是一张独立业务表，而是多个表聚合后的“样本事实表”。

它的作用是把一次 AI 检查、一次人工确认、对应成果物、对应输入快照、对应反思候选，整理成一条可用于 Prompt / Skill / Agent Bundle 优化的样本。

推荐定位：

```text
AI检查批次表
AI检查结果表
项目成果物表
质量经理确认记录表
反思候选表
    ↓ 聚合 / 快照 / 标准化
离线评测样本库
    ↓ OpenAPI / CSV
GEPA JSONL 样本集
```

## 2. 样本粒度

推荐样本粒度：

```text
一条样本 = 一个 AI 检查结果 + 一个最终人工确认
```

特殊情况：

| 场景 | 样本粒度 |
|---|---|
| AI 正确发现 | `AI检查结果编号 + 确认记录编号` |
| AI 错判 / 误报 | `AI检查结果编号 + 确认记录编号` |
| AI 部分正确 | `AI检查结果编号 + 确认记录编号` |
| 人工补录漏检 | `manual_miss + 确认记录编号` |
| 同一检查结果多次确认 | 只取最终确认，或用 `确认状态=最终` 过滤 |
| 同一成果物多次提交 | 样本绑定当次检查使用的提交版本或输入快照 |

建议主键：

```text
sample_id = 检查结果编号 + "__" + 确认记录编号
```

人工补录漏检：

```text
sample_id = "manual_miss__" + 确认记录编号
```

## 3. 跨表关系

### 3.1 主链路

```text
AI检查批次表.检查批次编号
    = AI检查结果表.关联检查批次

AI检查结果表.检查结果编号
    = 质量经理确认记录表.关联AI检查结果

AI检查结果表.关联成果物
    = 项目成果物表.成果物编号

质量经理确认记录表.确认记录编号
    = 反思候选表.来源确认记录
```

### 3.2 推荐关系图

```mermaid
erDiagram
  AI_CHECK_BATCH ||--o{ AI_CHECK_RESULT : "batch_id"
  AI_CHECK_RESULT ||--o{ HUMAN_CONFIRMATION : "check_result_id"
  PROJECT_DELIVERABLE ||--o{ AI_CHECK_RESULT : "deliverable_id"
  HUMAN_CONFIRMATION ||--o| REFLECTION_CANDIDATE : "confirmation_id"
  AI_CHECK_RESULT ||--o{ PROMPT_OPT_SAMPLE : "check_result_id"
  HUMAN_CONFIRMATION ||--o{ PROMPT_OPT_SAMPLE : "confirmation_id"
  PROJECT_DELIVERABLE ||--o{ PROMPT_OPT_SAMPLE : "deliverable_id"
  REFLECTION_CANDIDATE ||--o{ PROMPT_OPT_SAMPLE : "reflection_candidate_id"
```

## 4. 离线评测样本库字段设计

样本库建议分成 7 组字段。

### 4.1 样本标识字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `sample_id` | 文本 / 唯一 | 样本唯一编号 |
| `sample_status` | 单选 | 待清洗 / 可用 / 已入训练集 / 已入验证集 / 暂不使用 |
| `sample_type` | 多选 | normal / explicit_defect / false_positive / false_negative / boundary / high_risk / regression |
| `split` | 单选 | train / validation / test / unset |
| `difficulty` | 单选 | easy / medium / hard |
| `risk_focus` | 多选 | evidence / test_coverage / security_reliability / process_compliance / notification / severity |
| `defect_type` | 多选 | 成果物缺失 / 符合性问题 / 证据不足 / 严重度误判 / 责任人错误 / 通知错误 / 上下文缺失 |

### 4.2 来源外键字段

这些字段用于追溯，不建议删除。

| 字段 | 来源 |
|---|---|
| `source_batch_id` | AI检查批次表.检查批次编号 |
| `source_check_result_id` | AI检查结果表.检查结果编号 |
| `source_confirmation_id` | 质量经理确认记录表.确认记录编号 |
| `source_deliverable_id` | 项目成果物表.成果物编号 |
| `source_reflection_candidate_id` | 反思候选表.反思候选编号 |
| `source_project_id` | 项目表.项目编号 |
| `source_prompt_version` | AI检查批次表.使用智能体版本 |
| `source_asset_version` | AI检查批次表.经验资产版本 |

### 4.3 输入快照字段

这些字段是 GEPA 的 `input` 来源。建议做快照，不要只存关联。

| 样本库字段 | 来源表 | 说明 |
|---|---|---|
| `input_snapshot` | AI检查批次表.输入快照 | 当次检查使用的项目、活动、成果物、目录、提交记录快照 |
| `check_scope` | AI检查批次表.检查范围 | 全项目 / 阶段 / 活动 / 成果物 / 单次提交 |
| `artifact_type` | 项目成果物表.成果物类型 | 成果物类型 |
| `artifact_name` | 项目成果物表.成果物名称 | 成果物名称 |
| `acceptance_criteria` | 项目成果物表.成果物验收要求 | 检查标准 |
| `artifact_content_snapshot` | 成果物提交记录 / AI结果扩展字段 | 文件内容摘要或正文快照 |
| `project_context_snapshot` | AI检查批次表.输入快照 | 项目背景、阶段、活动、角色、目录等 |
| `retrieved_assets_snapshot` | AI检查结果表.引用经验资产 | 当次被召回或引用的经验资产 |

关键要求：`input_snapshot` 和 `artifact_content_snapshot` 应该尽量固化。否则离线评测时重新读取在线文档，样本内容可能已经变化。

### 4.4 AI 原始输出字段

这些字段是 GEPA 的 `baseline_output` 来源。

| 样本库字段 | 来源表 |
|---|---|
| `ai_conclusion` | AI检查结果表.AI结论 |
| `ai_issue_type` | AI检查结果表.问题类型 |
| `ai_severity` | AI检查结果表.严重程度 |
| `ai_description` | AI检查结果表.结论描述 / 问题描述 |
| `ai_evidence` | AI检查结果表.证据摘要 / 判断证据 |
| `ai_suggested_action` | AI检查结果表.建议动作 |
| `ai_raw_output` | AI检查结果表.AI原始输出 |
| `ai_confidence` | AI检查结果表.置信度 |

### 4.5 人工标准答案字段

这些字段是 GEPA 的 `label` 来源。

| 样本库字段 | 来源表 |
|---|---|
| `confirmation_type` | 确认记录表.确认类型 |
| `true_conclusion` | 确认记录表.真实结论 |
| `corrected_issue_type` | 确认记录表.修正问题类型 |
| `corrected_severity` | 确认记录表.严重程度修正 |
| `corrected_description` | 确认记录表.结论描述修正 |
| `corrected_owner` | 确认记录表.修正责任人 |
| `corrected_notification_targets` | 确认记录表.修正通知对象 |
| `expected_evidence` | 确认记录表.证据补充 / 确认依据 |
| `error_category` | 确认记录表.原因分类 |
| `error_reason` | 确认记录表.错误原因说明 |
| `expected_findings` | 漏检补录 / 人工修正内容 |

### 4.6 反思字段

这些字段是 GEPA 的 `reflection` 来源，尤其适合多组件优化。

| 样本库字段 | 来源表 |
|---|---|
| `reflection_type` | 反思候选表.候选类型 |
| `reflection_content` | 反思候选表.反思内容 |
| `root_cause` | 反思候选表.根因分析 |
| `trigger_conditions` | 反思候选表.触发条件 |
| `action_checklist` | 反思候选表.可执行动作清单 |
| `boundary_conditions` | 反思候选表.边界条件 |
| `expected_metric_improvement` | 反思候选表.预期改善指标 |
| `assetization_status` | 反思候选表.资产化状态 |

### 4.7 JSON 导出字段

建议在样本库里增加一个长文本字段：

```text
sample_json
```

它保存已经组装好的 JSON。后续 OpenAPI 拉取这一个字段即可生成 JSONL。

示例：

```json
{
  "sample_id": "R-2026-001__C-2026-001",
  "split": "train",
  "input": {
    "artifact_type": "评审记录",
    "artifact_name": "需求评审纪要",
    "artifact_content": "...",
    "acceptance_criteria": "...",
    "context": "...",
    "difficulty": "hard",
    "risk_focus": ["evidence_quality", "process_compliance"],
    "defect_type": ["证据不足", "成果物匹配错误"]
  },
  "baseline_output": {
    "prompt_version": "qa-checker-v1.7",
    "ai_conclusion": "不符合",
    "issue_type": "成果物缺失",
    "severity": "中",
    "evidence": ["..."],
    "raw_output": {}
  },
  "label": {
    "confirmation_type": "错判",
    "true_conclusion": "符合",
    "corrected_issue_type": "无问题",
    "corrected_description": "成果物已提交，但名称与标准名称不同",
    "expected_evidence": ["..."],
    "error_reason": "只按标准名称精确匹配，未使用别名和语义候选"
  },
  "reflection": {
    "root_cause": "AI 只按标准成果物名称精确匹配",
    "action_checklist": [
      "按标准成果物名称搜索",
      "按成果物别名搜索",
      "按项目编号和活动日期搜索",
      "计算语义相似度",
      "相似度达到候选阈值时输出疑似成果物需确认"
    ],
    "boundary_conditions": [
      "候选文件相似度过低时仍按缺失处理",
      "文件内容与成果物类型明显不一致时不得自动匹配"
    ]
  },
  "metadata": {
    "source": "feishu_aipaas",
    "source_batch_id": "BATCH-2026-001",
    "source_check_result_id": "R-2026-001",
    "source_confirmation_id": "C-2026-001",
    "source_reflection_candidate_id": "RC-2026-001"
  }
}
```

## 5. 生成方式

### 方式 A：AIPaaS 内部生成样本库

适合低代码闭环。

流程：

1. 质量经理完成确认记录。
2. 自动化流程触发“生成或更新样本库记录”。
3. 根据 `关联AI检查结果` 读取 AI 检查结果表。
4. 根据 `关联检查批次` 读取 AI 检查批次表。
5. 根据 `关联成果物` 读取项目成果物表。
6. 根据 `来源确认记录` 读取反思候选表。
7. 组装 `sample_json`。
8. 样本状态默认为 `待清洗`。
9. 人工或规则审核后改成 `可用`。

### 方式 B：离线脚本生成样本库

适合第一轮验证。

流程：

1. 从 5 张表导出 CSV。
2. 离线脚本按主链路 join。
3. 生成 JSONL。
4. 反写一份 `sample_id` 和 `sample_json` 到样本库。

### 方式 C：API 直接生成 JSONL

适合自动优化。

流程：

1. OpenAPI 拉取样本库中 `sample_status=可用` 的记录。
2. 读取 `sample_json` 字段。
3. 一行一个 JSON，写入 `.jsonl`。
4. 触发 GEPA 离线优化。

## 6. 聚合规则

### 6.1 以确认记录为主表

推荐主表：

```text
质量经理确认记录表
```

原因：

- 只有人工确认后的数据才有标准答案。
- 错判、漏检、部分正确都从确认记录中体现。
- 是否进入自进化、是否进入评测样本库也应该由确认记录控制。

### 6.2 只取最终确认

如果一个 AI 检查结果有多条确认记录，需要增加字段：

```text
是否最终确认
确认状态
确认版本
```

样本库只聚合最终确认。

### 6.3 漏检补录要单独成样本

漏检补录没有原始 AI 检查结果，或者原始 AI 检查结果是“无问题”。此时样本应保留：

```text
baseline_output.ai_conclusion = "无问题" 或 "未发现"
label.expected_findings = 人工补录问题
defect_type = ["漏检"]
sample_type = ["historical_false_negative"]
```

### 6.4 反思候选不是必填，但很有价值

没有反思候选的样本仍然可以用于 Prompt 优化。  
有反思候选的样本更适合用于 GEPA reflective dataset 和多组件优化。

## 7. 样本质量门槛

进入 `可用` 状态前建议检查：

| 检查项 | 要求 |
|---|---|
| 有输入 | `input_snapshot` 或 `artifact_content_snapshot` 不为空 |
| 有 AI 输出 | `ai_raw_output` 或 AI 结论字段不为空 |
| 有人工标签 | `confirmation_type` 和 `true_conclusion` 不为空 |
| 有错误归因 | 错判、漏检、部分正确样本必须有 `error_reason` |
| 有样本标签 | `sample_type`、`difficulty`、`risk_focus` 至少填写一部分 |
| 可复现 | 输入快照不能依赖实时读取会变化的文件 |
| 无泄漏 | 同一成果物相似版本不能同时进入 train 和 validation |

## 8. 给 GEPA 的导出视图

建议在样本库上建 3 个视图：

### 8.1 全部可用样本

筛选：

```text
sample_status = 可用
```

用途：完整样本池。

### 8.2 训练样本视图

筛选：

```text
sample_status = 可用
split = train
```

用途：GEPA trainset。

### 8.3 验证样本视图

筛选：

```text
sample_status = 可用
split = validation
```

用途：GEPA valset 和发布门禁。

验证集要分层，不要随机：

```text
每个 artifact_type 至少 1 条 medium + 1 条 hard
必须覆盖 false_positive / false_negative / boundary / high_risk
```

## 9. 和多组件优化的关系

这张聚合样本库可以直接支撑多组件优化。

| 优化组件 | 样本库主要字段 |
|---|---|
| `system_prompt` | 全量 input / label / baseline_output |
| `artifact_match_policy` | artifact_name、artifact_type、submission_info、错判原因、反思动作清单 |
| `compliance_checklist` | acceptance_criteria、corrected_description、expected_findings |
| `evidence_extraction_prompt` | ai_evidence、expected_evidence、证据补充、证据不足错误 |
| `risk_severity_policy` | ai_severity、corrected_severity、严重度误判 |
| `notification_policy` | 建议通知对象、修正通知对象、通知错误 |
| `asset_retrieval_policy` | retrieved_assets_snapshot、reflection.trigger_conditions、资产化状态 |

## 10. 最小实施版本

第一版样本库不必太复杂，先保证下面字段：

```text
sample_id
sample_status
sample_type
split
difficulty
risk_focus
defect_type

source_batch_id
source_check_result_id
source_confirmation_id
source_deliverable_id
source_reflection_candidate_id

input_snapshot
artifact_type
artifact_name
acceptance_criteria
artifact_content_snapshot

ai_raw_output
ai_issue_type
ai_severity
ai_evidence

confirmation_type
true_conclusion
corrected_issue_type
corrected_severity
corrected_description
expected_evidence
error_reason

reflection_content
action_checklist
boundary_conditions

sample_json
```

有了这些字段，就可以稳定导出 JSONL，支持 prompt-only 和多组件 GEPA 优化。

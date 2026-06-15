# 现有 AIPaaS 资产到 GEPA Prompt 优化样本集的映射方案

## 1. 结论

你现在这份《Agent 自进化方法论：从自我反思到可执行操作资产》已经具备 Prompt 优化所需的核心资产框架。

它不是只有方法论，而是已经包含了：

- 项目、活动、成果物、提交记录等业务上下文对象。
- AI 检查批次表、AI 检查结果表、质量经理确认记录表。
- 反思候选表、经验资产表、Prompt / Skill 文件资产表。
- 版本评测记录表、评测指标结果表、版本发布记录表。
- 人工确认结构化 Prompt、反思生成 Prompt、资产化过滤 Prompt、评测发布闸门 Skill。

所以现在不需要重新设计一套数据模型。下一步应该做的是：从这些表中抽取“离线优化样本”，输出为 GEPA 可读的 JSONL。

## 2. 哪些表是 GEPA 样本集的核心来源

第一轮 Prompt 优化不需要把所有表都导出。最小闭环只需要 5 类表。

| 资产表 | 在 GEPA 样本中的作用 | 必要性 |
|---|---|---|
| AI检查批次表 | 提供输入快照、检查范围、智能体版本 | 必需 |
| AI检查结果表 | 提供 AI 原始判断、证据、问题类型、严重度、建议动作 | 必需 |
| 质量经理确认记录表 | 提供人工标准答案、错误归因、修正结果 | 必需 |
| 项目成果物表 / 成果物提交记录表 | 提供成果物类型、验收要求、文件地址、版本 | 强烈建议 |
| Prompt / Skill资产表 | 提供基线 Prompt / Skill / Bundle 版本 | 强烈建议 |

第二阶段多组件优化再加入：

| 资产表 | 用途 |
|---|---|
| 反思候选表 | 作为 GEPA reflective dataset 的高价值反思来源 |
| 经验资产表 | 作为可优化组件，如 checklist、risk policy、asset retrieval skill |
| 版本评测记录表 | 保存每次离线优化任务 |
| 评测指标结果表 | 保存候选版本和基线版本的指标对比 |
| 版本发布记录表 | 控制灰度、发布和回滚 |

## 3. 从现有表到 JSONL 的字段映射

建议最终输出一行一个样本：

```json
{
  "sample_id": "CHECK_RESULT_ID__CONFIRM_ID",
  "split": "train",
  "input": {},
  "label": {},
  "baseline_output": {},
  "reflection": {},
  "scores": {},
  "metadata": {}
}
```

### 3.1 input：给 Agent 的输入

| JSONL 字段 | 来源表 | 来源字段 |
|---|---|---|
| `input.project_type` | 项目表 / AI检查批次表 | 项目类型、关联项目类型 |
| `input.check_scope` | AI检查批次表 | 检查范围、检查对象 |
| `input.artifact_type` | 项目成果物表 | 成果物类型 |
| `input.artifact_name` | 项目成果物表 | 成果物名称 |
| `input.acceptance_criteria` | 项目成果物表 / 项目活动表 | 成果物验收要求、活动验收要求 |
| `input.submission_info` | 成果物提交记录表 | 文件地址、提交版本号、提交说明、是否最新版本 |
| `input.context` | AI检查批次表 | 输入快照 |
| `input.retrieved_assets` | AI检查批次表 / AI检查结果表 | 使用智能体版本、经验资产版本、引用经验资产 |
| `input.difficulty` | 离线样本标注字段 | easy / medium / hard |
| `input.risk_focus` | 离线样本标注字段 | test_coverage / evidence / security / process_compliance 等 |
| `input.defect_type` | 质量经理确认记录表 / 反思候选表 | 错误类型、原因分类、候选类型 |

关键提醒：如果 AIPaaS 表里现在只有“文件地址”，没有“文件内容摘要 / 文本快照”，建议补一个字段。Prompt 优化需要稳定复现输入，不能每次评测都重新读在线文件，否则样本会漂移。

建议补充字段：

```text
成果物内容快照
成果物摘要
项目目录文件清单快照
检查输入快照哈希
```

### 3.2 baseline_output：优化前 Agent 的输出

| JSONL 字段 | 来源表 | 来源字段 |
|---|---|---|
| `baseline_output.ai_conclusion` | AI检查结果表 | AI结论 |
| `baseline_output.issue_type` | AI检查结果表 | 问题类型 |
| `baseline_output.severity` | AI检查结果表 | 严重程度 |
| `baseline_output.description` | AI检查结果表 | 结论描述 / 问题描述 |
| `baseline_output.evidence` | AI检查结果表 | 证据摘要 / 判断证据 |
| `baseline_output.suggested_action` | AI检查结果表 | 建议动作 |
| `baseline_output.raw_output` | AI检查结果表 | AI原始输出 |
| `baseline_output.prompt_version` | AI检查批次表 / Prompt资产表 | 使用智能体版本、版本号 |

### 3.3 label：人工标准答案

| JSONL 字段 | 来源表 | 来源字段 |
|---|---|---|
| `label.confirmation_type` | 质量经理确认记录表 | 确认类型 / 确认结论 |
| `label.true_conclusion` | 质量经理确认记录表 | 真实结论 |
| `label.corrected_issue_type` | 质量经理确认记录表 | 修正问题类型 |
| `label.corrected_severity` | 质量经理确认记录表 | 严重程度修正 |
| `label.corrected_description` | 质量经理确认记录表 | 结论描述修正 / 修正问题描述 |
| `label.corrected_owner` | 质量经理确认记录表 | 修正责任人 |
| `label.corrected_notification_targets` | 质量经理确认记录表 | 修正通知对象 |
| `label.expected_evidence` | 质量经理确认记录表 | 证据补充、确认依据 |
| `label.error_reason` | 质量经理确认记录表 | 原因分类、错误原因说明 |
| `label.expected_findings` | 质量经理确认记录表 / 人工补录 | 漏检补录的问题描述和证据 |

### 3.4 reflection：给 GEPA 反思模型的材料

| JSONL 字段 | 来源表 | 来源字段 |
|---|---|---|
| `reflection.type` | 反思候选表 | 候选类型 / 反思类型 |
| `reflection.root_cause` | 反思候选表 | 根因分析 |
| `reflection.reusable_experience` | 反思候选表 | 反思内容 / 可复用经验 |
| `reflection.trigger_conditions` | 反思候选表 | 触发条件 |
| `reflection.action_checklist` | 反思候选表 | 可执行动作清单 / 动作清单 |
| `reflection.boundary_conditions` | 反思候选表 | 边界条件 |
| `reflection.expected_metric_improvement` | 反思候选表 | 预期改善指标 |

如果第一轮只做 prompt-only，`reflection` 可以先作为辅助字段，不强制进入 Agent 输入。  
如果做多组件优化，`reflection.action_checklist` 可以直接喂给 `test_coverage_checklist`、`security_reliability_checklist`、`artifact_router_prompt` 等组件的改写逻辑。

### 3.5 scores：离线评分维度

你之前 GEPA 实验使用的是：

```text
requirement_alignment
evidence_quality
risk_classification
test_coverage_check
security_reliability_check
actionability
no_hallucination
```

这些分数可以从人工确认和自动 Grader 双来源计算。

| 分数 | 可从哪些字段推导 |
|---|---|
| `requirement_alignment` | AI结论 vs 真实结论、问题类型是否一致 |
| `evidence_quality` | 判断证据、证据补充、确认依据是否充分 |
| `risk_classification` | 严重程度、修正严重程度、问题类型 |
| `test_coverage_check` | 漏检补录、检查动作清单是否覆盖必查项 |
| `security_reliability_check` | 高风险问题、发布/回滚/审批类问题是否识别 |
| `actionability` | 建议动作、整改要求、责任人是否可执行 |
| `no_hallucination` | 证据是否来自输入快照，是否被人工判定为证据不足 |

第一轮可以不强求 AIPaaS 直接存这 7 个分数。可以先导出人工确认字段，再由离线 Grader 计算。

## 4. 推荐样本 ID 设计

建议不要只用 `case_id`。你的资产结构里，一次项目成果物可能多次检查、多次确认，所以样本 ID 应该追溯到检查结果和确认记录。

推荐：

```text
sample_id = 检查结果编号 + "__" + 确认记录编号
```

如果是人工补录漏检样本：

```text
sample_id = "manual_miss__" + 确认记录编号
```

如果是回归样本：

```text
sample_id = "regression__" + 历史检查结果编号
```

## 5. 训练 / 验证切分建议

结合你资产里的样本类型设计，建议切分时保留这些标签：

```text
sample_type:
  - normal
  - explicit_defect
  - historical_false_positive
  - historical_false_negative
  - boundary
  - high_risk
  - regression
```

验证集不要随机抽。建议每类成果物至少保留：

- 1 条 medium。
- 1 条 hard。
- 至少覆盖一个误报样本或漏检样本。

对当前质量经理平台场景，优先保证 validation 里有：

- 成果物缺失误判。
- 成果物符合性漏检。
- 证据不足。
- 严重度误判。
- 通知对象错误。
- 项目上下文缺失。

## 6. 现在最应该补的字段

你的资产框架已经足够，但为了真正导出给 Prompt 优化，建议在 AIPaaS 表里补 8 个字段。

| 建议补充字段 | 建议落表 | 原因 |
|---|---|---|
| `AI原始输出` | AI检查结果表 | 保留优化前输出，供 GEPA 对比 |
| `输入快照` | AI检查批次表 | 固化当时的项目、活动、成果物、文件列表 |
| `成果物内容快照` | 成果物提交记录表 / AI检查结果表 | 避免重新读取文件导致样本漂移 |
| `引用经验资产` | AI检查结果表 | 支持资产级归因 |
| `是否进入评测样本库` | 质量经理确认记录表 | 控制哪些确认进入 GEPA |
| `样本类型` | 质量经理确认记录表 / 离线样本库 | 支持分层验证 |
| `difficulty` | 离线样本库 | 支持 easy / medium / hard 分层 |
| `risk_focus` | 离线样本库 | 支持按风险方向优化 checklist |

## 7. 第一轮导出建议

不要一开始导出全部历史记录。建议先选 80 到 150 条高质量样本：

| 样本来源 | 建议数量 |
|---|---:|
| 正确发现 | 20-30 |
| 错判 / 误报 | 20-30 |
| 漏检补录 | 20-30 |
| 部分正确 | 20-30 |
| 边界 / 豁免 / 特殊模板 | 10-20 |
| 高风险 / 发布前回归 | 10-20 |

第一轮目标不是样本越多越好，而是每条样本都能回答：

```text
当时给 Agent 的输入是什么？
Agent 当时输出了什么？
质量经理为什么认为它对或错？
正确答案应该是什么？
这个案例应该优化哪个能力组件？
```

## 8. 和多组件优化的对应关系

你这份资产天然适合做多组件优化。

| 可优化组件 | 来源资产 |
|---|---|
| `system_prompt` | Prompt / Skill资产表中的系统 Prompt |
| `artifact_router_prompt` | 检查任务编排 Prompt、检查范围、检查对象 |
| `artifact_match_policy` | 成果物匹配 Skill、成果物匹配规则类经验资产 |
| `compliance_checklist` | 成果物符合性检查 Prompt、成果物符合性规则 |
| `risk_severity_policy` | 严重度规则、问题生成 Prompt |
| `evidence_extraction_prompt` | AI检查结果表中的证据摘要、人工补充证据 |
| `notification_policy` | 通知建议 Prompt / 通知策略资产 |
| `release_gate_rubric` | 离线评测与发布闸门 Skill |

推荐第一轮多组件 GEPA 开放：

```json
{
  "components_to_update": [
    "system_prompt",
    "artifact_match_policy",
    "compliance_checklist",
    "evidence_extraction_prompt"
  ],
  "fixed_components": [
    "release_gate_rubric",
    "grader_rubric"
  ]
}
```

先不要让 Grader 和发布闸门一起被优化，否则候选版本会出现“选手和裁判同时漂移”的风险。

## 9. 下一步实施顺序

1. 在 AIPaaS 里确认 `AI检查批次表`、`AI检查结果表`、`质量经理确认记录表` 是否已经有数据。
2. 检查是否有 `输入快照`、`AI原始输出`、`成果物内容快照`。
3. 如果没有，先补字段，不急着跑优化。
4. 从三张表导出 CSV 或 API JSON。
5. 用离线脚本 join 成 JSONL。
6. 抽查 10 条，确认没有错配。
7. 先跑 prompt-only 320/640 预算，作为从 AIPaaS 真实样本来的新基线。
8. 再跑多组件优化，重点看误报、漏检、证据质量、成果物符合性检查是否提升。

## 10. 最小导出 SQL / Join 逻辑

逻辑关系：

```text
AI检查批次表.检查批次编号 = AI检查结果表.关联检查批次
AI检查结果表.检查结果编号 = 质量经理确认记录表.关联AI检查结果
AI检查结果表.关联成果物 = 项目成果物表.成果物编号
AI检查结果表.关联成果物 = 成果物提交记录表.关联项目成果物
AI检查批次表.使用智能体版本 = Prompt资产表.版本号
```

导出时以 `质量经理确认记录表` 为主表最稳，因为只有经过确认的数据才适合进入优化样本库。

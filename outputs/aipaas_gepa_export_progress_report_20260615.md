# AIPaaS 样本库导出与 GEPA Prompt 优化接入进展报告

日期：2026-06-15

## 1. 背景

本阶段目标是把飞书 AIPaaS 中已经沉淀的 AI 检查、人工确认、反思候选和成果物数据，整理成可用于 GEPA Prompt 优化和后续多组件 Agent Bundle 优化的离线样本集。

此前的导出设想是从多张原始表分别导出：

```text
测试用例表
Agent 运行结果表
人工评审 / 标签表
```

但实际在 AIPaaS 平台上已经进一步建设了“离线评测样本库”，它本身就是跨表聚合后的样本事实表。因此脚本和导出方式也从“三表 join”调整为“样本库 Excel 直接标准化为 JSONL”。

## 2. AIPaaS 平台侧改动

### 2.1 新增离线评测样本库

平台侧新增或整理了“离线评测样本库”，用于承接多个业务对象的聚合结果。

它不是普通录入表，而是下列表的聚合物：

```text
AI检查批次表
AI检查结果表
项目成果物表
质量经理确认记录表
反思候选表
```

推荐样本粒度为：

```text
一条样本 = 一个 AI 检查结果 + 一个最终人工确认
```

对于人工补录漏检，可单独生成样本：

```text
sample_id = manual_miss__确认记录编号
```

### 2.2 关联对象数量限制后的设计调整

在 AIPaaS 中遇到限制：

```text
请求参数不合法：单对象关联对象数已达上限。
当前权益下，对象内最多可创建 20 个关联对象。
```

因此样本库没有继续做大量强关联字段，而是改为：

```text
少关联 + 多快照 + 文本外键
```

保留少量必要关联：

```text
关联确认记录表
关联AI检查结果表
关联反思候选表（可选）
```

其他来源信息改为文本 ID 或快照字段：

```text
来源批次ID
来源成果物ID
来源反思候选ID
来源项目ID
输入快照
AI原始输出
人工标注快照
反思快照
样本JSON
```

这个调整是合理的：GEPA 离线优化真正需要的是稳定、可复现的样本快照，而不是运行时强依赖跨表实时关联。

## 3. 当前飞书导出格式

本次飞书导出的文件为：

```text
/Users/macbookair/Downloads/离线评测样本库 2026-06-15_170849.xlsx
```

导出的字段包括：

```text
展示名称
输入快照
AI原始输出
人工标注快照
反思快照
样本ID
样本状态
数据划分
样本类型
难度
风险关注点
缺陷类型
关联确认记录表
关联AI检查结果表
来源批次ID
来源成果物ID
来源反思候选ID
来源项目ID
样本JSON
ID
创建人
创建时间
更新人
更新时间
```

其中最关键的字段是：

| 字段 | 用途 |
|---|---|
| `样本ID` | 作为 JSONL 的 `sample_id` |
| `样本状态` | 控制是否导出 |
| `数据划分` | 映射为 `train / validation / test / unset` |
| `样本类型` | 映射为 `input.sample_type` |
| `难度` | 映射为 `input.difficulty` |
| `风险关注点` | 映射为 `input.risk_focus` |
| `缺陷类型` | 映射为 `input.defect_type` |
| `样本JSON` | 拆分为 `input / baseline_output / label / reflection` |
| `来源批次ID` 等来源字段 | 写入 `metadata`，用于追溯 |

## 4. 当前样本 JSON 结构

本次导出的 `样本JSON` 中存在三类结构，脚本已做兼容。

### 4.1 中文聚合结构

```json
{
  "项目名称": "...",
  "AI检查结论": "...",
  "AI检查描述": "...",
  "人工确认结果": "...",
  "反思内容": "...",
  "建议动作": "..."
}
```

### 4.2 快照结构

```json
{
  "input_snapshot": "...",
  "ai_raw_output": "...",
  "human_label_snapshot": "...",
  "reflection_snapshot": "...",
  "project_name": "...",
  "batch_number": "..."
}
```

### 4.3 简化英文结构

```json
{
  "sample_id": "...",
  "project_name": "...",
  "ai_conclusion": "...",
  "human_conclusion": "...",
  "domain_tag": "...",
  "reflection_summary": "..."
}
```

这说明平台侧样本库已经具备可用数据，但字段结构还没有完全统一。脚本当前先做兼容转换，后续建议在 AIPaaS 内统一 `sample_json` schema。

## 5. 脚本改动

修改脚本：

```text
work/aipaas_to_gepa_jsonl_template.py
```

### 5.1 保留旧模式

旧的三表 CSV 模式仍然保留：

```bash
--cases
--runs
--reviews
```

适用于后续仍需要从原始表离线 join 的情况。

### 5.2 新增样本库 Excel 模式

新增参数：

```bash
--sample-library-xlsx
--include-status
--include-all-status
--test-as-validation
```

推荐命令：

```bash
python3 work/aipaas_to_gepa_jsonl_template.py \
  --sample-library-xlsx "/Users/macbookair/Downloads/离线评测样本库 2026-06-15_170849.xlsx" \
  --out outputs/software_qms_gepa_samples_from_aipaas_20260615.jsonl \
  --test-as-validation
```

### 5.3 兼容飞书 Excel 导出格式

飞书导出的 xlsx 含有部分 `openpyxl` 无法解析的数据校验 XML，读取时报错。因此脚本改为直接解析 xlsx 内部 OOXML：

```text
xl/worksheets/sheet1.xml
```

这样可以绕开 Excel 数据校验兼容性问题，稳定读取飞书导出的单表样本库。

### 5.4 样本状态过滤

默认导出以下状态：

```text
可用
已入训练集
已入验证集
```

默认跳过：

```text
待清洗
暂不使用
```

如果需要全量导出，可使用：

```bash
--include-all-status
```

### 5.5 split 处理

脚本会根据以下规则确定 `split`：

```text
样本状态 = 已入训练集 -> train
样本状态 = 已入验证集 -> validation
否则使用 数据划分 字段
```

如果加上：

```bash
--test-as-validation
```

则会把 `split=test` 改写为 `validation`，方便 GEPA 直接使用。

### 5.6 重复样本 ID 处理

本次导出中存在重复 `样本ID`。脚本已处理：

```text
首次出现：保留原 sample_id
重复出现：sample_id 后拼接记录 ID，保证 JSONL 中 sample_id 唯一
```

同时在 `metadata.original_sample_id` 中保留原始样本 ID。

## 6. 当前导出结果

输出文件：

```text
outputs/software_qms_gepa_samples_from_aipaas_20260615.jsonl
```

本次导出结果：

```text
Excel 总行数：30
导出样本：21
跳过样本：9
无效样本：0
唯一 sample_id：21
```

样本状态分布：

```text
可用：11
已入验证集：7
已入训练集：3
```

数据划分分布：

```text
train：10
validation：10
unset：1
```

样本类型覆盖：

```text
normal：10
explicit_defect：10
false_positive：9
false_negative：9
boundary：11
regression：11
high_risk：6
```

风险关注点覆盖：

```text
notification：14
severity：12
evidence：11
test_coverage：11
security_reliability：10
process_compliance：10
```

缺陷类型覆盖：

```text
通知错误：10
上下文缺失：9
严重度误判：8
符合性问题：8
责任人错误：8
成果物缺失：6
证据不足：6
```

## 7. 当前 JSONL 输出结构

脚本会将飞书样本库标准化为：

```json
{
  "sample_id": "SAMPLE-20260615-009",
  "split": "validation",
  "input": {
    "project_name": "...",
    "artifact_name": "...",
    "artifact_type": "",
    "artifact_content": "",
    "acceptance_criteria": "",
    "context": {},
    "difficulty": "hard",
    "risk_focus": [],
    "defect_type": [],
    "sample_type": []
  },
  "label": {
    "confirmation_type": "",
    "true_conclusion": "",
    "corrected_output": "...",
    "expected_findings": [],
    "expected_evidence": [],
    "review_comment": "...",
    "suggested_action": "..."
  },
  "baseline_output": {
    "prompt_version": "",
    "ai_conclusion": "...",
    "ai_description": "...",
    "agent_output": "...",
    "raw_output": {}
  },
  "reflection": {
    "content": "...",
    "action_checklist": [],
    "boundary_conditions": [],
    "root_cause": ""
  },
  "scores": {},
  "metadata": {
    "source": "feishu_aipaas_sample_library",
    "source_batch_id": "...",
    "source_check_result_id": "...",
    "source_confirmation_id": "...",
    "source_deliverable_id": "...",
    "source_reflection_candidate_id": "...",
    "source_project_id": "..."
  },
  "raw_sample_json": {}
}
```

这个结构已经可以用于 GEPA prompt-only 优化，也可以作为多组件优化的数据基础。

## 8. 当前不足

### 8.1 还有 1 条样本 split 为 unset

正式跑 GEPA 前建议在飞书里补齐：

```text
split = train 或 validation
```

### 8.2 部分结构化快照字段为空

当前 Excel 中部分样本的以下字段为空：

```text
输入快照
AI原始输出
人工标注快照
反思快照
```

多数信息暂时集中在 `样本JSON` 里。脚本已兼容，但后续多组件优化会更依赖结构化字段。

建议后续在 AIPaaS 样本库补齐：

```text
artifact_type
acceptance_criteria
artifact_content_snapshot
input_snapshot
ai_raw_output
human_label_snapshot
reflection_snapshot
```

### 8.3 评分字段暂未落库

当前 JSONL 的 `scores` 为空。后续有两种处理方式：

1. 离线 Grader 根据人工确认和 AI 输出计算 7 个维度分。
2. 在 AIPaaS 样本库增加评分字段，并随样本一起导出。

建议继续沿用已有 GEPA 实验中的维度：

```text
requirement_alignment
evidence_quality
risk_classification
test_coverage_check
security_reliability_check
actionability
no_hallucination
```

## 9. 对后续 GEPA 优化的影响

### 9.1 prompt-only 优化

当前 JSONL 已经可以支持 prompt-only 优化，尤其适合验证：

```text
AIPaaS 真实样本是否能带来比手工构造样本更好的优化效果
```

建议第一轮先跑：

```text
budget = 320 或 640
candidate_mode = prompt
components_to_update = system_prompt
```

### 9.2 多组件优化

这批样本也能支撑后续多组件优化，但需要进一步补齐结构化快照字段。

推荐优先开放的组件：

```text
system_prompt
artifact_match_policy
compliance_checklist
evidence_extraction_prompt
```

暂时固定：

```text
grader_rubric
release_gate_rubric
```

避免“候选 Prompt 和评分标准同时漂移”。

## 10. 下一步建议

1. 在飞书样本库中修正 1 条 `split=unset` 样本。
2. 统一 `样本JSON` schema，避免三种结构混用。
3. 补齐 `输入快照 / AI原始输出 / 人工标注快照 / 反思快照`。
4. 增加 `artifact_type / acceptance_criteria / artifact_content_snapshot`。
5. 用当前 21 条样本先跑一轮小预算 GEPA 测试，验证导出链路。
6. 样本量扩展到 80-150 条后，再进行 320/640 预算正式优化。
7. 后续通过 OpenAPI 拉取样本库记录，替代手动 Excel 导出。

## 11. 相关文件

脚本：

```text
work/aipaas_to_gepa_jsonl_template.py
```

本次 JSONL 输出：

```text
outputs/software_qms_gepa_samples_from_aipaas_20260615.jsonl
```

样本库聚合设计：

```text
outputs/aipaas_gepa_sample_library_aggregate_design.md
```

脚本修改说明：

```text
outputs/aipaas_sample_library_script_change_note.md
```

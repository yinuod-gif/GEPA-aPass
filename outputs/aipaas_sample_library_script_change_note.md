# 飞书离线评测样本库 Excel 导出脚本修改说明

## 1. 为什么要改

你现在从飞书导出的文件是“离线评测样本库”聚合表，不再是 `cases / runs / reviews` 三张 CSV。

所以脚本不应该继续按三表 join，而应该支持：

```text
飞书样本库 xlsx
  -> 读取样本ID、状态、数据划分、标签、来源ID、样本JSON
  -> 标准化为 GEPA JSONL
```

## 2. 已修改脚本

脚本位置：

```text
work/aipaas_to_gepa_jsonl_template.py
```

新增参数：

```bash
--sample-library-xlsx
--include-status
--include-all-status
--test-as-validation
```

旧的三表 CSV 参数仍然保留：

```bash
--cases
--runs
--reviews
```

## 3. 当前 Excel 字段映射

| 飞书导出字段 | JSONL 位置 |
|---|---|
| 样本ID | `sample_id` |
| 数据划分 | `split` |
| 样本状态 | `metadata.sample_status` |
| 样本类型 | `input.sample_type` |
| 难度 | `input.difficulty` |
| 风险关注点 | `input.risk_focus` |
| 缺陷类型 | `input.defect_type` |
| 来源批次ID | `metadata.source_batch_id` |
| 关联AI检查结果表 | `metadata.source_check_result_id` |
| 关联确认记录表 | `metadata.source_confirmation_id` |
| 来源成果物ID | `input.artifact_name` / `metadata.source_deliverable_id` |
| 来源反思候选ID | `metadata.source_reflection_candidate_id` |
| 来源项目ID | `metadata.source_project_id` |
| 样本JSON | `raw_sample_json`，并拆入 `input / baseline_output / label / reflection` |

## 4. 兼容的样本 JSON 结构

脚本已兼容三类结构。

### 中文聚合结构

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

### 快照结构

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

### 简化英文结构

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

## 5. 推荐运行命令

```bash
python3 work/aipaas_to_gepa_jsonl_template.py \
  --sample-library-xlsx "/Users/macbookair/Downloads/离线评测样本库 2026-06-15_170849.xlsx" \
  --out outputs/software_qms_gepa_samples_from_aipaas_20260615.jsonl \
  --test-as-validation
```

默认只导出：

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

如果要全部导出：

```bash
python3 work/aipaas_to_gepa_jsonl_template.py \
  --sample-library-xlsx "/Users/macbookair/Downloads/离线评测样本库 2026-06-15_170849.xlsx" \
  --out outputs/software_qms_gepa_samples_all_from_aipaas_20260615.jsonl \
  --include-all-status \
  --test-as-validation
```

## 6. 本次导出结果

当前文件共有 30 行。

默认过滤后：

```text
导出样本：21
跳过样本：9
无效样本：0
```

split 分布：

```text
train: 10
validation: 10
unset: 1
```

建议把 `unset` 那条样本在飞书里补成 `train` 或 `validation` 后再用于正式 GEPA 实验。

## 7. 下一步建议

现在脚本已经能从飞书样本库导出 JSONL，但当前 Excel 里部分样本的 `输入快照`、`AI原始输出`、`人工标注快照`、`反思快照` 四个独立字段为空，主要依赖 `样本JSON`。

为了后续多组件优化更稳，建议飞书样本库后续补齐：

```text
输入快照
AI原始输出
人工标注快照
反思快照
artifact_type
acceptance_criteria
artifact_content_snapshot
```

这样 GEPA 能更准确地区分问题来自成果物匹配、符合性检查、证据抽取，还是通知/严重度策略。

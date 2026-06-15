# 320 预算标签增强推理实验结果

运行目录：
`outputs/real_gepa_software_qms_20260610T073217Z`

样本配置：

- total = 104, train = 88, validation = 16
- 样本文件 = `outputs/software_qms_gepa_samples_balanced_val2_tagged.jsonl`
- 每类成果物 = 11 train + 2 validation
- 训练难度分布 = 每类 2 easy + 5 medium + 4 hard
- 验证难度分布 = 每类 1 medium + 1 hard
- 成果物类型 = api_doc, ci_log, code, design_doc, pr, release_note, requirement, test_case
- 候选模式 = prompt
- 优化组件 = system_prompt
- Grader = hybrid / LLM-as-judge 语义评分

核心结果：

```json
{
  "best_idx": 5,
  "best_validation_score": 0.8409375,
  "num_candidates": 11,
  "total_metric_calls": 320,
  "candidate_mode": "prompt",
  "components_to_update": ["system_prompt"]
}
```

候选分数：

```json
[
  0.743725,
  0.7684375,
  0.8359375,
  0.8062812500000001,
  0.825225,
  0.8409375,
  0.816875,
  0.7778125,
  0.7996875,
  0.81400625,
  0.7715625
]
```

相对本轮基线：

- 0.743725 -> 0.8409375
- 绝对提升：0.0972125
- 相对提升：约 13.1%

相对第一次 tagged / 标签增强反思：

- 0.7396875 -> 0.8409375
- 绝对提升：0.10125
- 相对提升：约 13.7%

相对第二轮 320：

- 0.73328125 -> 0.8409375
- 绝对提升：0.10765625
- 相对提升：约 14.7%

最佳维度分数：

```json
{
  "requirement_alignment": 0.8999999999999999,
  "evidence_quality": 0.90625,
  "risk_classification": 0.93125,
  "test_coverage_check": 0.5125,
  "security_reliability_check": 0.7875,
  "actionability": 0.95625,
  "no_hallucination": 0.9875
}
```

本轮实验的关键信号是：标签不只进入 GEPA 的 reflective dataset，还被同步纳入质量检查 Agent 的推理输入结构。GEPA 生成的最佳候选 Prompt 明确要求输入包含 `difficulty`、`risk_focus`、`defect_type`，并要求围绕这些标签覆盖风险类型、测试覆盖、安全可靠性、发布治理、文档完整性等检查点。

在同样 104 条样本、16 条验证集、同样 320 预算、同样 prompt-only / system_prompt 优化条件下，标签增强推理将最佳验证分提升到 0.8409375，显著高于第一次 tagged 标签增强反思实验的 0.7396875，也高于第二轮 320 非完整标签推理基准的 0.73328125。

从搜索过程看，本轮不是后期偶然刷新，而是在早期快速找到强候选：Iteration 1 从 0.743725 提升到 0.7684375，Iteration 2 进一步提升到 0.8359375，Iteration 6 刷新到最终最佳 0.8409375。后续候选继续扩展 Pareto front，但没有超过全局 best。

从维度表现看，`security_reliability_check` 从第一次 tagged 的 0.6000 提升到 0.7875，`test_coverage_check` 从 0.3500 提升到 0.5125，说明把标签同步传入推理输入后，模型更能利用 `risk_focus` 和 `defect_type` 来识别安全可靠性缺口与测试覆盖缺口。

同时也要注意一个工程边界：虽然 `test_coverage_check` 已经从 0.3500 明显提升到 0.5125，但它仍然是 7 个维度中最低的一个，说明测试覆盖缺口识别仍是当前 Prompt 的主要短板。下一轮可以围绕 `test_or_gate_gap`、边界条件、异常路径、回归测试、发布门禁、CI 失败定位等方向做 targeted optimization。

结论：320 预算标签增强推理带来了显著增益，可以作为当前阶段新的 prompt-only 基准结果。相较于“标签增强反思”，本轮更准确地验证了“标签进入 Agent 推理输入”对质量检查任务的价值，尤其提升了安全可靠性、证据质量和测试覆盖相关能力。

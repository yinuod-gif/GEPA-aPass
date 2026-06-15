# GEPA 960 预算 mini4 实验结果

运行目录：`outputs/【960次预算 mini4】real_gepa_software_qms_20260611T072126Z`

样本配置：

- total = 104, train = 88, validation = 16
- 样本文件 = `outputs/software_qms_gepa_samples_balanced_val2_tagged.jsonl`
- 候选模式 = `prompt`
- 优化组件 = `system_prompt`
- minibatch = 4
- Grader = hybrid / LLM-as-judge 语义评分

核心结果：

```json
{
  "best_idx": 24,
  "best_validation_score": 0.8853125,
  "num_candidates": 29,
  "total_metric_calls": 965,
  "candidate_mode": "prompt",
  "components_to_update": ["system_prompt"]
}
```

相对 640 预算 mini4：

- 预算消耗：642 -> 965，增加 323 calls，约 +50.3%
- 候选数量：23 -> 29，增加 6 个，约 +26.1%
- 最佳验证分：0.8953125 -> 0.8853125，下降 0.0100
- 最佳路径：`0 -> 1 -> 6 -> 10 -> 13` 变为 `0 -> 4 -> 6 -> 7 -> 20 -> 24`

最佳维度分数：

```json
{
  "requirement_alignment": 0.9437500000000002,
  "evidence_quality": 0.90625,
  "risk_classification": 0.9687500000000001,
  "test_coverage_check": 0.65,
  "security_reliability_check": 0.8375000000000001,
  "actionability": 0.9687500000000001,
  "no_hallucination": 1.0
}
```

本轮实验的关键信号是：预算提升到 960 后，GEPA 的搜索空间确实扩大了，候选数量从 640/mini4 的 23 个增加到 29 个，最佳路径也从 5 个节点拉长到 6 个节点，并在 Iteration 54 才由 program 24 小幅刷新 best。但更高预算没有带来更高全局最优分，最终 best_validation_score 为 0.8853125，低于 640/mini4 的 0.8953125。

从维度看，960/mini4 相比 640/mini4 提升了 risk_classification、actionability 和 no_hallucination，但 test_coverage_check 从 0.75625 回落到 0.65，security_reliability_check 从 0.85625 回落到 0.8375。也就是说，新增预算探索到了更规范、更稳的候选，但没有保住 640/mini4 在测试覆盖和安全可靠性上的最强优势。

Candidate tree 的前沿显示，program 7、11、20、23、27、28 仍有局部样本优势，其中 program 28 的 security_reliability_check 达到 0.9004375，但综合分只有 0.88278125，未超过 program 24。这说明后半段搜索产生了有价值的局部前沿，但这些局部优势没有合成为新的全局最佳。

结论：960/mini4 说明单纯增加预算已经开始进入平台期。下一步不宜继续只堆预算，而应优先做分层 minibatch，确保每轮训练小批量固定覆盖 hard、test_coverage 和 security 样本；同时把测试覆盖和安全可靠性作为候选保留条件，或进一步改进样本与 Grader。

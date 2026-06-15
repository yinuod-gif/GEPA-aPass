# 640 预算 minibatch 对照实验综合结论

两轮 640 预算实验说明，minibatch 大小会显著改变 GEPA 的搜索路线。在相同 tagged 样本集、相同 seed、相同验证集和相同 prompt-only 优化设置下，minibatch=4 生成了更多候选，并取得更高的最佳验证分 0.8953；minibatch=6 虽然在需求对齐、证据质量、风险分类、可执行性和无幻觉等通用维度上更强，但 test_coverage_check 从 0.7563 降到 0.4813，security_reliability_check 从 0.8563 降到 0.7188，导致综合分回落到 0.8541。当前阶段更适合把 minibatch=4 作为开放探索配置，把 minibatch=6 用于后期复核或稳定性验证；下一步应优先尝试 960 预算 / minibatch=4，并引入分层 minibatch，确保每轮都覆盖 hard、test_coverage 和 security 样本。

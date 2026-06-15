# GEPA 多组件综合优化设计方案

## 1. 改造目标

当前实验是 `candidate_mode=prompt`，且只优化 `components_to_update=["system_prompt"]`。下一阶段应从“单一总 Prompt 优化”升级为“多组件 Agent 配置优化”，让 GEPA 不只改写系统提示词，而是同时搜索质量检查 Agent 的关键能力模块。

目标不是一次性放开所有变量，而是建立一个可控的多组件优化面：

- 提升 `test_coverage_check`、`security_reliability_check` 等短板维度。
- 把 `difficulty`、`risk_focus`、`defect_type` 从输入标签进一步转化为路由、检查清单和评分权重。
- 让优化结果以版本清单形式上线，而不是只覆盖一段 Prompt 文本。
- 保留质量阀门、回滚、灰度和人工审核能力，避免自动优化直接污染线上。

## 2. 多组件优化对象

建议把 Agent 拆成 8 类可优化组件。

| 组件 | 当前状态 | 优化方式 | 主要影响维度 |
|---|---:|---|---|
| `system_prompt` | 已优化 | GEPA 文本变异 | 全局行为、风险意识 |
| `artifact_router_prompt` | 新增 | GEPA 文本变异 | 成果物类型识别、检查路径 |
| `risk_focus_policy` | 新增 | GEPA 文本/规则混合 | risk_classification、security |
| `test_coverage_checklist` | 新增 | GEPA 文本变异 | test_coverage_check |
| `security_reliability_checklist` | 新增 | GEPA 文本变异 | security_reliability_check |
| `evidence_extraction_prompt` | 新增 | GEPA 文本变异 | evidence_quality、no_hallucination |
| `output_schema_template` | 新增 | 受约束模板变异 | actionability、可读性 |
| `grader_rubric` | 谨慎新增 | 离线对照优化 | 评分稳定性、回归检测 |

其中 `grader_rubric` 不建议和 Agent Prompt 同轮直接联动上线。可以在离线实验中优化或校准，但线上候选必须用固定 Grader 复核，避免“选手和裁判一起漂移”。

## 3. 推荐架构

多组件优化应引入 `Prompt Bundle / Agent Bundle` 概念。每次 GEPA 输出的不再是一段文本，而是一份版本化配置。

```json
{
  "bundle_id": "qms_agent_bundle_20260612_001",
  "base_bundle": "qms_agent_bundle_640mini4_best",
  "optimizer": {
    "name": "GEPA",
    "budget": 960,
    "minibatch": 4,
    "seed": 2,
    "candidate_mode": "multi_component"
  },
  "components": {
    "system_prompt": "...",
    "artifact_router_prompt": "...",
    "risk_focus_policy": "...",
    "test_coverage_checklist": "...",
    "security_reliability_checklist": "...",
    "evidence_extraction_prompt": "...",
    "output_schema_template": "..."
  },
  "quality_gates": {
    "best_validation_score_min": 0.8953,
    "no_dimension_regression_gt": 0.03,
    "test_coverage_check_min": 0.75,
    "security_reliability_check_min": 0.85,
    "no_hallucination_min": 0.98
  }
}
```

## 4. 优化流程

1. 样本沉淀  
   飞书 AIPaaS 继续收集用户输入、Agent 输出、人工修订、通过/驳回结果，并补齐 `artifact_type`、`difficulty`、`risk_focus`、`defect_type` 标签。

2. 触发离线优化  
   当样本达到阈值，例如新增有效标签样本 `>= 80`、hard 样本 `>= 20`、或线上质量连续低于阈值时，触发离线 GEPA Skill。

3. 分组件候选生成  
   GEPA 每轮可选择改写一个或多个组件，但需要记录 `changed_components`，便于后续归因。

4. 固定验证集复核  
   所有候选必须经过固定验证集、固定 Grader、固定质量阀门，不允许只看 minibatch 局部提升。

5. 消融验证  
   对最优 bundle 做组件级 ablation：只替换 `test_coverage_checklist`、只替换 `security_reliability_checklist`、只替换 `evidence_extraction_prompt`，判断收益来自哪里。

6. 灰度上线  
   通过阀门的 bundle 先进入 `shadow` 或小流量灰度，观察真实线上反馈，再覆盖默认版本。

## 5. 搜索策略

建议分三阶段推进。

| 阶段 | 搜索范围 | 预算建议 | 目的 |
|---|---|---:|---|
| V1 | `system_prompt` + 两个 checklist | 320/640 | 优先补 test/security 短板 |
| V2 | 加入 router、risk policy、evidence prompt | 640/960 | 提升标签到推理路径的转化 |
| V3 | 加入 output template 和阈门配置 | 960+ | 优化可执行性和上线稳定性 |

第一轮多组件实验不建议超过 3 个组件同时开放，否则难以判断分数变化来自哪个组件。推荐起步配置：

```json
{
  "candidate_mode": "multi_component",
  "components_to_update": [
    "system_prompt",
    "test_coverage_checklist",
    "security_reliability_checklist"
  ],
  "budget": 640,
  "reflection_minibatch_size": 4,
  "component_mutation_policy": {
    "max_components_per_candidate": 2,
    "must_keep_output_schema": true,
    "prefer_weak_dimensions": [
      "test_coverage_check",
      "security_reliability_check"
    ]
  }
}
```

## 6. 质量阀门

多组件优化的上线阀门应比 prompt-only 更严格。

硬阀门：

- `best_validation_score >= 当前线上版本 - 0.005`，若目标是升级则应 `>= 当前线上版本 + 0.01`。
- `no_hallucination >= 0.98`。
- `test_coverage_check` 不低于当前线上版本。
- `security_reliability_check` 不低于当前线上版本。
- 每个成果物类型至少 1 条 medium + 1 条 hard 验证样本通过。

软阀门：

- 候选在 Pareto front 上不能只靠单一维度拉高。
- 组件 diff 可解释，不能出现与 QMS 无关或过度泛化的指令。
- 对 hard 样本的失败原因需要可归类，不能集中爆在同一类成果物。

## 7. 工程改造点

需要把现有 prompt-only 运行脚本拆成以下结构：

```text
qms_agent/
  components/
    system_prompt.md
    artifact_router_prompt.md
    risk_focus_policy.md
    test_coverage_checklist.md
    security_reliability_checklist.md
    evidence_extraction_prompt.md
    output_schema_template.md
  bundle_manifest.json
  runner.py
  grader.py
  optimizer/
    component_registry.py
    multi_component_program.py
    gepa_runner.py
    quality_gate.py
```

核心抽象：

```python
class OptimizableComponent:
    name: str
    kind: str
    value: str
    constraints: dict
    owner_metric_dims: list[str]

class AgentBundle:
    bundle_id: str
    components: dict[str, OptimizableComponent]
    fixed_runtime_config: dict
    quality_gates: dict
```

运行时由 `AgentBundle` 组装完整 Agent；优化时由 `component_registry` 告诉 GEPA 哪些组件允许变异、哪些组件必须固定。

## 8. 实验对照设计

第一批实验建议这样排：

| 实验 | 更新组件 | 预算 | 目的 |
|---|---|---:|---|
| A0 | `system_prompt` | 640 | prompt-only 复现基线 |
| A1 | `system_prompt` + `test_coverage_checklist` | 640 | 验证测试覆盖补强 |
| A2 | `system_prompt` + `security_reliability_checklist` | 640 | 验证安全可靠性补强 |
| A3 | `system_prompt` + 两个 checklist | 640 | 验证短板联合优化 |
| A4 | A3 + `evidence_extraction_prompt` | 960 | 验证证据质量与无幻觉稳定性 |

优先判断：

- 多组件是否超过 640/mini4 prompt-only 的 `0.8953125`。
- `test_coverage_check` 是否能稳定高于 `0.75625`。
- `security_reliability_check` 是否能稳定高于 `0.85625`。
- 是否出现 `no_hallucination` 或 `requirement_alignment` 回退。

## 9. 结论

多组件综合优化的核心收益，是把 GEPA 从“改一段总指令”升级为“改一个可上线、可回滚、可归因的 Agent Bundle”。短期最值得开放的不是所有组件，而是 `system_prompt + test_coverage_checklist + security_reliability_checklist`。这正好对准当前 960 预算实验暴露出的平台期：继续堆预算已经不够，需要扩大可优化结构，并让弱维度拥有独立的可变异空间。

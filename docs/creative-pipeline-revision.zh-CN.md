# Eureka 创意流程修正方案

## 1. 修正目标

这次修正的目标，不是削弱项目的“启迪式创意”能力，而是纠正当前流程中过度抽象、过度扰动、缺少现实锚点的问题。

新的目标应定义为：

> 在保留启发、重构、类比、新关系假设能力的前提下，让创意生成建立在真实信息、明确约束、证据关联和落地可行性之上。

也就是说，后续系统不应再追求“仅仅看起来有创意”，而应追求：

- 有信息依据的创意
- 有关联构建的创意
- 有新关系假设的创意
- 有验证路径的创意
- 有落地可能性的创意

## 2. 现有问题总结

当前流程的问题可以概括为四个方面：

### 2.1 先扰动、后贴题，导致偏题

系统当前会先做框架扰动、假设改写、远距离类比，再拼装候选方案。这种流程更容易产生“陌生化输出”，但不保证贴近用户任务。

### 2.2 缺少研究层，导致没有现实锚点

当前输入主要只有用户 prompt 和极少上下文，没有正式的信息搜集、来源整理、证据提取和洞察合成过程。模型只能依靠内部统计知识和抽象推演。

### 2.3 候选方案生成过于模板化

候选 proposal 目前更像从几类固定框架中拼出结果，而不是基于任务、证据和约束重新生成真正的方案。

### 2.4 评审偏“新奇”，不够偏“可用”

当前 critic 会评估 novelty、surprise、transfer depth，但缺少更强的现实性判断，例如：

- 是否真的解决用户问题
- 是否适配用户场景
- 是否与已有信息一致
- 是否能形成执行路径

## 3. 新的总体流程

建议把原本的单条创意链路，升级为下面这条完整工作流：

1. `Brief Intake`
   - 接收任务、目标、对象、限制条件、输出要求
2. `Task Clarification`
   - 识别信息缺口，补齐关键信息
3. `Research Planning`
   - 规划需要搜集的信息维度
4. `Source Collection`
   - 收集外部信息、案例、背景材料
5. `Evidence Extraction`
   - 提取事实、观点、趋势、矛盾、机会点
6. `Relationship Mapping`
   - 建立信息之间的关系、冲突、因果、类比、迁移可能
7. `Hypothesis Generation`
   - 形成新的关系假设和机会假设
8. `Creative Expansion`
   - 在证据与假设基础上进行发散创意
9. `Candidate Synthesis`
   - 生成多个可执行候选方案
10. `Grounded Critique`
   - 从价值、可行性、证据一致性、差异化等角度筛选
11. `Recommendation`
   - 输出最终建议及其依据、风险、下一步验证方法

## 4. 新增核心模块

### 4.1 Brief Clarifier

职责：

- 把用户一句话需求整理成结构化 brief
- 识别任务类型
- 识别当前缺少的关键输入

输入示例：

- 想解决什么问题
- 面向谁
- 约束是什么
- 期待输出什么形式
- 是否更偏探索还是更偏落地

输出：

- `clarified_brief`
- `missing_information`
- `assumed_constraints`

### 4.2 Research Planner

职责：

- 先决定“需要知道什么”，再去生成创意

建议至少规划以下研究维度：

- 用户与受众
- 场景与任务链路
- 市场与竞品
- 行业案例
- 技术边界
- 执行成本
- 风险与合规

输出：

- `research_questions`
- `source_types`
- `priority_topics`

### 4.3 Source Collector

职责：

- 收集外部材料，不让生成只靠闭门推断

来源包括：

- 用户上传资料
- 项目内知识库
- 网页搜索结果
- 行业文章与案例
- 历史任务会话

输出：

- `documents`
- `source_metadata`

### 4.4 Evidence Extractor

职责：

- 从原始材料中提炼可复用证据，而不是把长文本直接喂给创意模块

证据类型建议包括：

- 事实
- 用户痛点
- 现有做法
- 失败模式
- 趋势信号
- 关键约束

输出：

- `evidence_items`

每条证据都应保留：

- 来源
- 摘要
- 类型
- 可信度
- 时效性

### 4.5 Relationship Mapper

这是本次修正里最关键的新模块之一。

职责：

- 不只是搜集信息，而是构建信息之间的关系网络

重点关系类型：

- 因果关系
- 冲突关系
- 支撑关系
- 用户需求与方案能力的匹配关系
- 跨来源重复出现的共识关系
- 反常识的张力关系

输出：

- `relationship_graph`
- `clusters`
- `tensions`
- `opportunity_spaces`

### 4.6 Hypothesis Generator

职责：

- 基于关系图谱，不直接跳到创意，而是先形成新的关系假设

例如：

- 如果把 A 用户痛点与 B 行业机制连接，会不会形成新的机会点
- 如果当前失败模式源于约束 X，那是否可以通过 Y 重新定义任务结构
- 如果两个看似不相关的趋势共同出现，是否意味着新的产品方向

输出：

- `relationship_hypotheses`
- `opportunity_hypotheses`
- `testable_assumptions`

### 4.7 Grounded Creativity Engine

这是对当前 Eureka 内核的升级，而不是推翻。

保留的能力：

- reframing
- trigger
- analogy
- divergence
- critique

但新的运行原则应改成：

- 先基于证据
- 再进行重构
- 先近域关联
- 后远域类比
- 先任务贴合
- 再追求惊喜

### 4.8 Grounded Critic

新 critic 需要从“创意评审”升级为“落地创意评审”。

建议新增评分维度：

- task_fit
- evidence_alignment
- feasibility
- differentiation
- clarity
- testability

原有维度可以保留，但权重应下调：

- novelty
- surprise
- transfer_depth

建议总原则：

> 如果一个方案很新奇，但不贴任务、不贴证据、不知道怎么做，就不应该成为优胜方案。

## 5. 对现有模块的具体修改建议

### 5.1 Frame Analyzer 改造

当前问题：

- 过于关注“是否需要扩展框架”
- 不够关注“当前任务到底是什么”

修改方向：

- 新增对目标、对象、约束、输出形式的显式分析
- 新增“当前最缺哪类信息”的判断
- 新增“哪些假设必须先被验证”的判断

新的输出建议：

- `task_frame`
- `known_constraints`
- `missing_information`
- `premature_assumptions`
- `reframing_opportunities`

### 5.2 Awe Trigger 改造

当前问题：

- 默认就是“强行扩展”，容易把任务带偏

修改方向：

- 从强制扰动改成条件触发
- 只有当任务已完成基础理解和研究后，再使用 trigger
- trigger 应分为两类：
  - `grounded_trigger`
  - `wild_trigger`

建议默认顺序：

1. 先用 grounded trigger 打开新视角
2. 如果已经有足够证据，再允许 wild trigger 做远距离启发

### 5.3 Divergence Lab 改造

当前问题：

- 更强调“改写假设”，不强调“提出有用候选”

修改方向：

- 发散对象从“抽象 framing”改为“机会空间 + 方案方向”
- 每个发散候选都必须说明：
  - 依赖哪些证据
  - 解决哪个问题
  - 适合哪个对象
  - 为什么和现有做法不同

### 5.4 Analogy Bridge 改造

当前问题：

- 默认就是远域类比，容易显得聪明但失真

修改方向：

- 引入三级类比策略：
  - `near_analogy`
  - `adjacent_analogy`
  - `distant_analogy`
- 默认先近域，再相邻域，最后才允许远域
- 远域类比必须附带“可迁移结构说明”
- 不能只给 poetic analogy，必须给 operational mapping

### 5.5 Candidate Proposal 生成逻辑重写

这是最需要优先改的地方。

当前问题：

- proposal 不是模型真正基于任务生成，而是按预设模板拼接

修改方向：

- 取消当前硬编码 proposal 拼接逻辑
- 改为基于以下输入动态生成：
  - clarified brief
  - evidence pack
  - relationship hypotheses
  - chosen reframing
  - chosen analogies
  - constraints

每个 candidate 至少包含：

- 核心创意
- 目标用户
- 解决问题
- 为什么现在值得做
- 依赖哪些证据
- 如何落地
- 风险与验证路径

### 5.6 Creative Critic 重写为 Grounded Critic

当前问题：

- 仍然太容易给“看起来有想法”的方案高分

修改方向：

- 引入淘汰规则，而不只是打分

建议直接淘汰的情形：

- 与任务目标不一致
- 没有证据支撑
- 依赖明显未经验证的关键假设
- 落地路径模糊
- 只是概念包装，没有明确价值

## 6. 数据模型调整建议

建议新增以下实体：

- `ClarifiedBrief`
- `ResearchPlan`
- `SourceDocument`
- `EvidenceItem`
- `RelationshipEdge`
- `InsightCluster`
- `Hypothesis`
- `CandidatePlan`
- `EvaluationDecision`

候选方案不应再只是一个字符串 proposal，而应是结构化对象。

建议结构：

- `title`
- `summary`
- `target_user`
- `problem_statement`
- `core_mechanism`
- `evidence_refs`
- `assumptions`
- `novel_relationship`
- `execution_path`
- `risks`
- `validation_plan`

## 7. 新的提示词原则

所有提示词都应遵守以下原则：

### 7.1 先贴题，再发散

先确认任务目标、对象、约束、证据，再做创意扩展。

### 7.2 先近域，再远域

优先从同领域或相邻领域找关联，不足时再考虑远域迁移。

### 7.3 先关系构建，再关系跳跃

先解释现有信息之间如何连接，再提出新的关系假设。

### 7.4 先候选方案，再概念包装

先产出有操作性的方案骨架，再决定如何表达得有创意。

### 7.5 先验证，再自信

所有高创新想法都应该标注哪些部分是事实、哪些是推断、哪些要验证。

## 8. 实施优先级

### P0：先修“偏题”和“悬空”

- 重写 candidate proposal 生成逻辑
- 增加 structured brief
- 增加 grounded critic
- 下调默认 trigger 强度
- 下调远域类比默认权重

### P1：补上研究层

- 增加 research planning
- 增加 source collection
- 增加 evidence extraction
- 增加 evidence-based candidate generation

### P2：补上关系构建层

- 增加 relationship mapping
- 增加 hypothesis generation
- 把 relationship hypotheses 接入创意生成

### P3：前端透明化

- 可视化 evidence board
- 可视化 relationship graph
- 可视化 candidate comparison
- 可视化 why-this-idea 面板

## 9. 验收标准

修正完成后，系统输出应具备以下特征：

- 不再只是“很新奇”，而是“新奇但说得通”
- 不再只是“抽象重构”，而是“围绕真实任务重构”
- 不再只是“远类比灵感”，而是“有来源依据的机会判断”
- 不再只是“一个脑洞”，而是“一个可解释、可验证、可落地的方案”

用户看到结果后，理想感受应从：

> 这个想法怎么这么怪

变成：

> 这个想法有点新，但我能理解它为什么成立，也知道下一步怎么验证。

## 10. 建议的第一批落地改造

如果直接开始开发，建议第一批就做下面 6 件事：

1. 取消当前硬编码 candidate proposal 拼装逻辑
2. 新增 `ClarifiedBrief` 和 `GroundedCandidate` 数据结构
3. 给 `Frame Analyzer` 增加 `missing_information` 与 `assumptions_to_test`
4. 新增 `Research Planner` 与 `Evidence Extractor`
5. 把 `Creative Critic` 改成“带淘汰规则”的 `Grounded Critic`
6. 在前端预留证据、关系、假设、方案四块展示区域

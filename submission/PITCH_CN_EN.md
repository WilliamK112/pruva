# 痛点 · 功能 · 与飞书的区别

中文为主，英文对照。可直接用于路演口述、一页纸、评委问答。

---

## 一句话

**中文：** 今天 Agent 已经能行动，企业却不能结算。Pruva 是 Agent 的主张结算层。

**EN:** Today, agents can act, but enterprises cannot settle. Pruva is the claim-settlement layer for AI agents.

---

## 痛点 Pain

企业缺的不是更聪明的对话，而是：**一条 Agent 说出来的话，能不能当成决策或生产动作。**

| # | 中文 | English |
| --- | --- | --- |
| 1 | 流畅的话被当成事实。聊天、日志、模型自评都不能证明主张成立。 | Fluent text is treated as fact. Chat, logs, and LLM self-scores do not prove a claim. |
| 2 | 两个 Agent 结论相反时，系统凭语气选一个，没有冲突对象。 | When agents disagree, the system picks by tone. Conflict is not a first-class object. |
| 3 | 工具失败后任务仍显示完成。 | A timed-out tool still marks the task done. |
| 4 | 高风险动作没有回滚、没有人批、没有收据。 | High-risk actions lack rollback, approval, and a receipt. |
| 5 | 记忆和 Trace 被误当成治理：记住了 ≠ 可采信；调用过 ≠ 已证实。 | Memory and traces are mistaken for governance. Stored ≠ admissible. Called ≠ verified. |
| 6 | Skill 是一次性脚本，换行业就要重写整套 Agent。 | Skills are one-off scripts, not a reusable capability layer. |

**2030：** Agent 从 3 个变成 3000 个，这个问题更严重，不会消失。  
**2030 test:** More agents make unsettled claims more dangerous. This is infrastructure.

飞书、AgentTeams、LangSmith 各管一块：

| 已有 | 它解决的 | 它不解决的 |
| --- | --- | --- |
| 飞书 aily | 在飞书里协作、拆活、交文档 | 主张是否可采信、跨系统结算 |
| AgentTeams | 谁和谁在房间里协作 | 这句话能不能成为企业决策 |
| LangSmith / 日志 | 调用过什么 | 主张是否成立 |

---

## 项目功能 Functions

**定位：** Agent 基础设施，不是运维机器人，也不是飞书应用。  
**Category:** Agent infrastructure — not an ops bot, not a Feishu app.

**唯一原则：** 主张在结算前不是事实。  
**Thesis:** A claim is not a fact until it is settled.

### 功能清单

1. **主张结算 Claim settlement**  
   把输出收成主张、证据、冲突、裁决。没有裁决，就不能变成决策，也不能触发副作用。  
   Typed Claim / Evidence / Conflict / Verdict. No verdict → no decision, no side effect.

2. **四角色协同 Four distinct agents（映射 AgentTeams）**  
   - 协调器 Coordinator = Manager：拆任务、重规划  
   - 调查员 Investigator = Worker：只取证，提交未结算主张  
   - 验证器 Verifier = Worker：只裁决，不能写生产  
   - 执行器 Executor = Worker：裁决通过后才动  

3. **验证金字塔 Verification pyramid**  
   先模式和外部状态，再跨源对证，最后才允许模型评判，不够就升级给人。  
   Deterministic → external state → cross-source → LLM last → human.

4. **Skill 工程 Skill registry**  
   取证、绑主张、对证、裁决、策略、回滚都是可复用 Skill。换行业只换 Skill 包。  
   Discover → authorize → schema → invoke → validate → trace.

5. **风险门禁 Risk gates**  
   R0 自动 / R1 审计 / R2 必须回滚计划 / R3 必须人批 / R4 多方。  
   R0 auto · R1 audit · R2 rollback required · R3 human · R4 multi-party.

6. **共享状态 + 轨迹 + 有边界记忆**  
   一次运行里的任务图、证据、裁决可回放。未标记记忆不得升格为事实。  
   Shared run state + traces. Unmarked memory is never a fact.

---

## 和飞书有什么区别 vs Feishu / Lark Aily

飞书 aily 是很好的**办公协作 Agent 产品**。Pruva 是**主张结算基础设施**。  
Feishu Aily is an office Agent product. Pruva is a settlement plane.

```
人 / 群 / 文档
    ↑
飞书 aily          协作与执行：在飞书里把活干完
    ↑
AgentTeams         比赛要求的多 Agent 房间
    ↑
Pruva              主张过了才能变成决策或动作
```

| | 飞书 aily | Pruva |
| --- | --- | --- |
| 类别 | 飞书里的 AI 同事 | 任何协作平面上的结算层 |
| 成功标准 | 任务做完、文档交出 | 主张被结算，或被明确拒绝 |
| 冲突 | 汇总或人看 | 必须立案，比较证据 |
| 验证 | 工作流节点、生成评测、人审 | 金字塔，LLM 不能当第一关 |
| 绑定 | 飞书账号与套件 | AgentTeams + 可换工具 |
| 开源 | 闭源 SaaS | Apache-2.0 |

**评委一句话：**  
飞书让 Agent 在办公套件里协作执行。Pruva 让任何套件上的 Agent 主张，在变成企业决策之前先被结算。

**Judge line:**  
Feishu helps agents collaborate and execute inside an office suite. Pruva decides whether an agent claim may become an enterprise decision.

不是反飞书。飞书可以当前端，AgentTeams 当协作底座，Pruva 当放行合同。  
Not anti-Feishu. Feishu can be the UI; AgentTeams the collaboration OS; Pruva the release contract.

---

## Demo 要证明什么

不要一路绿灯。要出现：工具超时、证据冲突、主张被驳回、R3 卡住等人。  
Do not show a green path. Show timeout, conflict, rejected claim, R3 waiting for a human.

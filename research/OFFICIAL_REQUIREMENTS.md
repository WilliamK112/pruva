# GOAI 新智基座（Agent Infra）官方要求整理

Source priority:

1. https://www.goaihz.com/tracks （赛道详情页，2026-08-16 抓取）
2. https://developer.aliyun.com/article/1750732 （阿里云官方赛道启动文）
3. https://www.goaihz.com/news/official-launch
4. https://github.com/agentscope-ai/AgentTeams （v1.2.2，2026-08-08）

二手媒体仅作交叉核对，不以 SEO 稿为技术依据。

## 1. 赛道定位

不是“谁的 Agent 更聪明”，而是：

> 谁能把多个 Agent 组织成一个可治理、可观测、可进化的生产级系统。

考察三维：

- 团队协同
- 可验证、可回滚
- 持续进化

对应官方底座：

- **AgentTeams（必选协同设计基点）**：Manager–Team Leader–Worker
- **AgentLoop（推荐观测评估飞轮）**：观测、评估、自进化

## 2. 硬约束 Gate

| Gate | 要求 | 初赛 | 复赛 |
| --- | --- | --- | --- |
| >= 3 distinct functional agents | 身份、边界、协同关系清晰 | 设计必须有 | 必须可运行 |
| AgentTeams mapping | 角色编排、任务拆解、上下文传递、协同执行、状态追踪 | 必须说明 | 必须落到代码包 |
| End-to-end loop | 输入→拆解→传递→工具→验证→证据→审批回滚→经验 | 必须说明 | 必须演示 |
| Skill 必选 | 可复用能力抽象，不是一次性脚本 | 必须有清单 | 必须可调用 |
| Context 至少 2/4 | Memory / RAG / Shared State / Trace | 设计 2+ | 实现 2+ |
| MCP | 推荐；不用则必须有工具契约 | 设计即可 | 可替换到 MCP |
| Observability | 推荐 Trace/Log/Metrics 中 1–2 类 | 设计即可 | 最好有运行证据 |
| Human approval + rollback + audit | 高风险动作必须有 | 必须设计 | 必须可演示 |
| Open source | 协议、边界、复用物 | 必须说明 | 仓库可访问 |

## 3. 初赛提交（今天 23:59 CST）

必交：

1. **作品简介**：500 字以内。项目名称约 20 字；问题与场景、核心方案、创新点与差异化、开放/复用价值、当前进展。
2. **方案 PPT / PDF**：场景与价值、方案设计、Skill 与工具、可行性、Agent 分工、任务拆解、上下文、验证、异常、安全、风险、开源计划。

可选：

3. AgentTeams 代码包 / 仓库链接（非强制，有则加分于工程可信度）

官方明确：**初赛不强制提交可运行代码。**

## 4. 复赛 / 决赛（规划用）

- 8-24：Top 30
- 9-03：可执行 AgentTeams 代码包 + Demo / 视频
- 9-10：Top 15
- 9-22 / 9-23：线下决赛

## 5. 官方评审权重

| 维度 | 权重 |
| --- | --- |
| 场景价值与行业可复制性 | 25 |
| 多 Agent 协同与自主闭环 | 25 |
| Skill 工程体系与生态复用 | 25 |
| 工程落地、运行验证与安全可审计 | 20 |
| 开放 / 开源贡献 | 5 |

个性化核验：

- AgentTeams 不是点名工具，要看映射是否真实
- Skill 看输入输出、失败、版本、复用，不是 prompt 堆砌
- 阿里云产品不按数量加分

## 6. 官方推荐生态评估（对本项目）

| 组件 | 决定 | 理由 |
| --- | --- | --- |
| AgentTeams | **USE** | 硬性设计基点。Manager / Team / Worker / Human / Room / Skills CR |
| Cloud Skills | **LATER** | 复赛可把结算 Skill 发布到官方 Skills 门户 |
| Nacos | **LATER** | 与我们的 Skill Registry 接口兼容，初赛不引入运维负担 |
| Higress | **LATER** | 工具契约按 MCP/Higress consumer-token 模型设计，MVP 用本地 tool contract |
| PolarDB | **NO** | MVP 用 SQLite；数据模型可迁 PostgreSQL |
| RocketMQ | **NO** | MVP 进程内事件总线足够证明状态机 |
| LoongSuite / AgentScope Studio | **LATER** | Trace schema 对齐 OpenTelemetry GenAI |
| AgentLoop | **LATER** | 复赛把 run/trace/eval 导出为 AgentLoop 兼容包 |

## 7. 官方参考场景 vs 我们的用法

官方启发：零人工运维、智能客服、软件研发、金融风控。

我们采用：

- **Infra primitive**：Claim / Evidence / Settlement
- **第一垂直 Demo**：生产事故处置（官方方向一）
- **可复制证明**：同一运行时换 Skill 即可服务变更发布、理赔审核

避免做成“又一个运维 Agent 应用”。

## 8. AgentTeams 必须映射的概念

来源：https://github.com/agentscope-ai/AgentTeams README + k8s-native docs（2026-08）

| AgentTeams | 含义 |
| --- | --- |
| Manager | 中心编排 Agent，创建 Worker / Team，不直接做业务执行 |
| Team | 一个 Leader + members；Team Room 不含 Manager |
| Team Leader | 接收 Manager 任务，对内拆解与调度 |
| Worker | 最小执行单元：runtime + Matrix 账号 + MinIO + Gateway consumer |
| Human | L1/L2/L3 权限，可介入 Room |
| Skills | Manager 可向 Worker 下发；`Worker.spec.skills`；Nacos remote skills |
| MCP | 声明在 Worker/Manager/Team CRD，凭证停在 Higress |
| Matrix Room | 全可见、可人工介入的通信平面 |
| MinIO | Agent 间文件/证据交换，降低 token |
| Higress | LLM / MCP / 凭证代理 |

## 9. 初赛评分策略（对本团队）

今天优化目标：

1. 让评委 30 秒判断这是 **Agent Infra** 不是 App
2. AgentTeams 映射表无牵强
3. Skill 有 registry / schema / 权限 / 失败策略
4. 有一个真实、可复制的小闭环
5. 诚实标注进度，不伪造 benchmark

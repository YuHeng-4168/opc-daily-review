# Context Connectors

OPC Daily Review is local-first by default. External context is optional and should be used only when it improves judgment.

## Supported Context Types

| Source | Best for | Typical evidence |
|---|---|---|
| Knowledge base / IMA | User background, operating methods, prior notes, company context | Notes, source cards, playbooks |
| Feishu/Lark Docs | Plans, meeting notes, project docs, course drafts | Doc sections, decisions, todos |
| Feishu/Lark Base | Structured work records, CRM, project tracking, metrics | Rows, fields, views, status |
| Tencent Docs | Online docs, sheets, smart pages, shared planning docs | Doc text, tables, task lists |
| Local files | Private logs, exported CSV/JSON/Markdown | Files in user-approved folders |

## Retrieval Rules

1. Ask or infer the narrowest useful scope.
2. Read only the minimum required source.
3. Do not upload private records to another service unless the user explicitly asks.
4. Never expose internal IDs, tokens, private links, phone numbers, or unrelated personal content.
5. If facts conflict, report the conflict instead of silently choosing.
6. Distinguish evidence from inference.

## Source Labels

When producing advice, label the basis:

- `日记记录`: from daily/weekly OPC records.
- `知识库`: from retrieved personal/company/operation notes.
- `飞书文档`: from Feishu/Lark documents.
- `多维表格`: from Feishu/Lark Base rows or views.
- `腾讯文档`: from Tencent Docs.
- `推断`: reasoned from available evidence, not directly stated.

Example:

```text
判断依据：
- 日记记录：最近 5 条记录里有 3 条提到“交付被会议打断”。
- 多维表格：项目状态表里 A/B 两个项目都卡在“待确认需求”。
- 推断：当前瓶颈更像需求确认不足，而不是执行力不足。
```

## Better Advice Pattern

Use external context to improve:

1. Goal alignment: Is today's work close to declared goals?
2. Reality check: Do docs/tables confirm progress or expose drift?
3. Prioritization: Which task has the highest leverage now?
4. Memory: What has the user tried before?
5. Data support: Are there repeated blockers, delayed projects, or ignored opportunities?

## Connector-Specific Guidance

### Knowledge Base / IMA

Use for user/company background, established methods, content strategy, and prior operating knowledge. Prefer searching for the current project name, goal, customer segment, course name, or repeated blocker.

Do not dump retrieved private content. Summarize only what supports the current judgment.

### Feishu/Lark Docs

Use when the user provides a document link or asks to review plans, meeting notes, project docs, course drafts, or weekly reports.

Extract:

- Goals and decisions
- Open tasks
- Deadlines
- Named blockers
- Reusable wording or strategy

### Feishu/Lark Base

Use for structured evidence. Good fields:

- project/status/owner/deadline
- project_type/project_start/project_due/cycle_plan
- completed_work/pending_work/ready_to_start
- missing_resources/start_conditions
- customer/stage/next action
- content title/platform/publish status
- revenue/cost/result
- energy/mood/day records

Compare table facts with diary records. If the user says progress is good but the table shows many stale rows, point that out gently.

Recommended Base table schema for OPC project management:

| Field | Type | Notes |
|---|---|---|
| `项目` | Text | Project or client name |
| `项目类型` | Single select | 课程培训, 咨询服务, 内容/IP, AI工具/自动化, 电商/跨境, 交付项目, 社群/陪跑, 内部建设 |
| `状态` | Single select | 想法, 准备中, 进行中, 阻塞, 暂停, 完成 |
| `开始日期` | Date | Planned or actual start |
| `截止日期` | Date | Due date |
| `周期计划` | Text | Sprint, milestone, validation cycle |
| `已完成工作` | Long text | Latest completed work |
| `待完成工作` | Long text | Remaining work |
| `准备启动工作` | Long text | Tasks that can start now |
| `缺失资源` | Long text | Missing people, data, budget, access, material, decision |
| `启动条件` | Long text | Required conditions before starting |
| `收入` | Number | Optional |
| `支出` | Number | Optional |
| `收入类型` | Single select | 课程收入, 咨询费, 项目服务费, 产品销售, 佣金/分成, 其他收入 |
| `支出类型` | Single select | 工具订阅, 广告投放, 外包协作, 差旅交通, 学习资料, 物料设备, 其他支出 |
| `能量` | Number | 1-10 |
| `卡点` | Long text | Current blocker |
| `下一步` | Long text | Next action |

When syncing with Base, prefer field-level summaries and aggregates over raw table dumps.

### Tencent Docs

Use for shared planning docs, online spreadsheets, smart pages, and public-facing drafts. If the user wants edits or publishing, get clear confirmation.

## Anti-Flattery With Context

External context makes critique more useful. Use it carefully:

```text
从日记看，你这周很忙；但从项目表看，真正推进到下一状态的项目只有 1 个。问题可能不是努力不够，而是动作没有打到关键节点。明天建议先处理“需求确认”这一项。
```

## Privacy-Safe Output

Avoid:

- Full private doc excerpts
- Customer names unless necessary
- Phone numbers, addresses, IDs, tokens
- Raw table dumps

Prefer:

- Aggregates
- Short paraphrases
- Field-level summaries
- Clear source labels

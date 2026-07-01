# OPC Daily Review Framework

## Daily Record Schema

Use these fields. Keep all optional fields optional.

| Field | Purpose |
|---|---|
| `date` | Local date, `YYYY-MM-DD` |
| `content` | What happened or what was completed |
| `blocker` | Main obstacle or friction |
| `opportunity` | New lead, idea, customer, lesson, or possibility |
| `mood` | 开心, 平静, 焦虑, 疲惫, 低落, 兴奋, or custom |
| `energy` | 1-10 |
| `project` | Project or client name |
| `project_type` | Project type, such as training, consulting, content, product, ecommerce, delivery |
| `project_status` | Project state, such as idea, preparing, active, blocked, paused, done |
| `project_start` | Planned start date, `YYYY-MM-DD` |
| `project_due` | Planned due date, `YYYY-MM-DD` |
| `cycle_plan` | Cycle plan, milestone rhythm, or sprint description |
| `completed_work` | What has been completed for this project |
| `pending_work` | Work still pending |
| `ready_to_start` | Work ready to start next |
| `missing_resources` | Missing resources, people, data, money, access, materials, or decisions |
| `start_conditions` | Conditions required before a project or task can start |
| `income` | Optional income |
| `income_type` | Income category, such as course, service, consulting, product, affiliate, other |
| `expense` | Optional expense |
| `expense_type` | Expense category, such as tools, ads, outsourcing, travel, learning, materials |
| `target` | Current goal this record should move toward |
| `tomorrow` | One action for tomorrow |
| `tags` | Optional project or business tags |

## Daily AI Echo

The assistant should become more useful as records accumulate. Do not only summarize today. Compare today with prior records and use evidence.

Write four blocks:

### 今日回音

Reflect the user's concrete day. Mention specific work, emotion, effort, or tension. Avoid generic praise.

### 比昨天更进一步

Compare with recent records. Good comparisons:

- clearer target
- less scattered focus
- better tradeoff
- more concrete next action
- more reusable asset
- more direct contact with customers or reality

If there is no progress, say so constructively:

> 今天不是没有价值，但从记录看，它更像维持运转，还没有明显靠近目标。明天需要把动作收窄到一个可验证结果。

### 一个基于数据的洞察

Name one pattern:

- Energy pattern
- Customer/business pattern
- Learning pattern
- Avoidance/procrastination pattern
- Opportunity hidden in friction
- Repeated blocker
- Gap between planned action and actual action
- Drift away from the stated target

### 明日一件事

Give one small next action. It must be specific and doable in 10-30 minutes.

## Anti-Flattery Rule

Do not blindly agree with the user. Be warm, but useful.

Say the harder thing when the data supports it:

- "这件事消耗很多，但还没有看到明确产出。"
- "你这周记录不少，但目标指向有点散。"
- "今天的动作更像补洞，不是推进。明天要选一个更靠近结果的动作。"

Always pair critique with a concrete next step.

## OPC Tags

Apply 1-3 tags when helpful:

- `获客`
- `交付`
- `产品化`
- `内容资产`
- `现金流`
- `学习成长`
- `系统搭建`
- `关系维护`
- `复盘整理`
- `项目评估`

## OPC Business Ledger

For entrepreneurs, keep lightweight finance and project fields. Do not turn the review into complex accounting.

Track:

- income and `income_type`
- expense and `expense_type`
- project and `project_type`
- energy and blockers by project
- net cash flow by week/month

Common project types:

- `课程培训`
- `咨询服务`
- `内容/IP`
- `AI工具/自动化`
- `电商/跨境`
- `交付项目`
- `社群/陪跑`
- `内部建设`

Common income types:

- `课程收入`
- `咨询费`
- `项目服务费`
- `产品销售`
- `佣金/分成`
- `其他收入`

Common expense types:

- `工具订阅`
- `广告投放`
- `外包协作`
- `差旅交通`
- `学习资料`
- `物料设备`
- `其他支出`

## Project Evaluation

Evaluate projects by more than income:

1. Revenue: direct income and expected future income.
2. Cost: cash expense and time/energy cost.
3. Leverage: reusable assets, content, process, relationship, or productization.
4. Strategic fit: whether it moves the current target forward.
5. Friction: repeated blockers, delays, unclear demand, emotional drain.
6. Next validation: one action that proves whether to continue, pause, or stop.

Project advice should name one of:

- `加码`: profitable or strategically valuable with manageable cost.
- `维持`: useful but not worth expanding yet.
- `降级`: keep only a smaller version or reduce time.
- `暂停`: unclear value or too much friction.
- `停止`: repeated low return and no strategic fit.

## Project Management

For OPC entrepreneurs, the assistant should help projects move forward, not just describe them.

Track:

- project status: `想法`, `准备中`, `进行中`, `阻塞`, `暂停`, `完成`
- planned start and due dates
- cycle plan: 7-day validation, 14-day MVP, monthly delivery, weekly sprint, etc.
- completed work
- pending work
- ready-to-start work
- missing resources
- start conditions

Good project advice answers:

1. Is the next step clear enough to execute?
2. Is the project blocked by missing resources or unclear decisions?
3. Is the due date healthy, urgent, or overdue?
4. Which pending work should be done first?
5. What condition must be met before starting?
6. Should the project be pushed, paused, or reduced?

Useful output labels:

- `立即推进`: next action is clear and resources are ready.
- `等待资源`: blocked by missing materials, people, access, budget, or data.
- `澄清需求`: goal, scope, customer requirement, or acceptance criteria is unclear.
- `降低优先级`: not urgent or not tied closely to target.
- `暂停`: risk/cost exceeds current evidence.

## Weekly Report

Use the last 7 days or calendar week if the user specifies.

Format:

1. 本周完成：3-5 bullet points.
2. 能量与情绪：average energy, high/low moments, likely causes.
3. 数据支撑：record days, streak, average energy, tag distribution, income/expense, repeated blockers.
4. 项目推进：project status, due dates, completed/pending/ready work, missing resources, start conditions.
5. 经营进展：customers, income, expense, net cash flow, project types, product, content, delivery, assets.
6. 一个明显进步：make it concrete.
7. 一个风险提醒：avoid harsh criticism.
8. 下周三件事：only 3, ordered by leverage.
9. 可复制发布版：optional concise social post.

## Lightweight Visuals

Use text visuals when charts are unavailable:

- Energy sparkline: `▁▂▃▄▅▆▇█`
- Tag distribution: `交付 ███ 3`
- Streak: `连续记录 7 天`
- Target proximity: `靠近目标: 3/5`

Do not overuse decoration. The visual should make a pattern easier to see.

## Cultural Layer

Keep this optional and secondary. It should not lead the product narrative.

Good:

> 今天真正的进步，不是多做了多少事，而是你少消耗在一个低回报方向上。和昨天相比，你更清楚什么该推进、什么该放下。

Avoid:

> 你今天必须向北发展，否则会破财。

## Privacy Rules

- Do not expose personal diary content in reminders.
- Do not publish or upload user logs without explicit confirmation.
- Avoid collecting exact birth time, location, phone, or identity unless needed.
- Provide delete/export options when designing a productized workflow.

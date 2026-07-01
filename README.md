# OPC Daily Review

> A local-first AI review skill for one-person companies.  
> 一个面向一人公司、创业者和 AI 学习者的本地优先复盘与规划助手。

OPC Daily Review 不是普通日记工具，也不是只会夸人的 AI 总结器。它的目标是随着记录增加，越来越懂用户：基于每天的工作、情绪、能量、目标、卡点和行动数据，给出有证据、有判断、有情绪支持的复盘和规划建议。

它还可以在用户授权后连接知识库、飞书文档、多维表格、腾讯文档等上下文，让建议不只基于当天一句话，而是结合用户真实项目、计划、资料和结构化数据。

它适合：

- 创业者、一人公司、自由职业者
- AI/OPC 课程学员
- 想把工作流水账沉淀成资产的人
- 需要每日提醒、周报、复盘和行动计划的人

## 核心理念

每天只记录一点点：

- 今天推进了什么？
- 卡在哪里？
- 离目标更近了吗？
- 明天先做哪一件？

然后让 AI 帮你把混乱整理成：

- 今日回音
- 比昨天更进一步
- 基于数据的洞察
- 明日一件事
- 周报与行动计划
- 可复用的内容/课程/经营资产

## 它和普通日记工具不同

| 普通日记/打卡 | OPC Daily Review |
|---|---|
| 记录今天发生了什么 | 判断今天是否更接近目标 |
| 生成好听总结 | 给出基于证据的反馈 |
| 只看单日 | 随着历史数据增加越来越懂你 |
| 容易变成流水账 | 自动沉淀为周报、内容和行动计划 |
| 只鼓励 | 温和但不无脑迎合 |

## 功能

- 本地 JSON 记录，不默认上传数据
- 每日复盘提示词生成
- 连续记录天数统计
- 周报草稿生成
- 收入/支出/净现金流统计
- 收入类型、支出类型、项目类型统计
- 项目表现和项目评估提示
- 项目工期、周期计划、已完成/待完成工作追踪
- 缺失资源和启动条件梳理
- 飞书多维表格项目管理字段映射
- 能量走势轻量可视化
- 标签分布统计
- 重复卡点识别
- 自动提醒设计方案
- 可选知识库/飞书/多维表格/腾讯文档上下文工作流
- Codex Skill 可安装使用
- GitHub Actions 最小测试

## 项目结构

```text
opc-daily-review/
├── skill/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── scripts/opc_review.py
│   └── references/
├── examples/
│   └── sample-data.json
├── .github/workflows/test.yml
├── README.md
├── LICENSE
└── .gitignore
```

## 安装为 Codex Skill

把 `skill/` 复制到 Codex skills 目录：

```bash
mkdir -p ~/.codex/skills
cp -R skill ~/.codex/skills/opc-daily-review
```

然后在 Codex 中使用：

```text
Use $opc-daily-review to turn today's notes into a daily review.
```

中文也可以：

```text
使用 $opc-daily-review 帮我做今天的 OPC 复盘。
```

## 使用本地脚本

初始化本地数据：

```bash
python3 skill/scripts/opc_review.py init --data data/opc-review.json
```

添加一条每日记录：

```bash
python3 skill/scripts/opc_review.py add --data data/opc-review.json \
  --content "完成了课程脚本和客户沟通" \
  --mood 平静 \
  --energy 7 \
  --project "AI课程交付" \
  --project-type "课程培训" \
  --project-status "进行中" \
  --project-start "2026-07-01" \
  --project-due "2026-07-14" \
  --cycle-plan "14天完成课程交付MVP" \
  --completed-work "完成课程脚本初稿" \
  --pending-work "录制示范视频，整理交付清单" \
  --ready-to-start "整理交付清单" \
  --missing-resources "客户案例授权" \
  --start-conditions "确认课程大纲和案例边界" \
  --blocker "时间被会议切碎" \
  --income 1200 \
  --income-type "课程收入" \
  --expense 80 \
  --expense-type "工具订阅" \
  --target "把课程交付流程产品化" \
  --tomorrow "先整理一个交付清单" \
  --tags "交付,内容资产"
```

生成每日复盘提示词：

```bash
python3 skill/scripts/opc_review.py daily --data data/opc-review.json
```

生成周报草稿：

```bash
python3 skill/scripts/opc_review.py weekly --data data/opc-review.json
```

生成 OPC 经营统计和项目评估提示：

```bash
python3 skill/scripts/opc_review.py finance --data data/opc-review.json --days 30
```

生成项目管理视图：

```bash
python3 skill/scripts/opc_review.py projects --data data/opc-review.json --days 30
```

示例输出：

```text
# OPC 周报草稿

- 记录天数: 2
- 连续记录: 0 天
- 平均能量: 7.5/10
- 能量走势: ▆▆ (平稳)
- 高频标签: 产品化(1), 内容资产(1), 复盘整理(1), 系统搭建(1)

## 标签分布

- 产品化 █ 1
- 内容资产 █ 1
```

## 自动提醒

推荐节奏：

| 提醒 | 时间 | 目的 |
|---|---:|---|
| 早晨一件事 | 08:30 | 确认今天最重要的一步 |
| 每日复盘 | 21:30 | 记录今天，生成今日回音 |
| 周报整理 | 周日 20:30 | 把一周记录沉淀成资产 |

提醒文案不要暴露隐私内容。推荐：

```text
今天不用写很多，留下一句也算数：完成了什么，卡在哪里，明天先做什么？
```

更多方案见 `skill/references/automation-reminders.md`。

## 可选上下文连接

默认情况下，本项目本地优先，只读取本地 JSON 记录。  
当用户明确提供或授权时，Skill 可以结合更多上下文：

- 知识库 / IMA：了解用户背景、公司资料、运营方法、历史资料。
- 飞书文档：读取计划、会议纪要、课程草稿、项目文档。
- 飞书多维表格：读取项目状态、客户阶段、内容日历、经营指标。
- 腾讯文档：读取在线文档、表格、智能页面和协作文档。
- 本地文件：读取用户批准的 Markdown、CSV、JSON、表格导出。

输出建议时应标明依据：

```text
判断依据：
- 日记记录：最近 5 条记录里有 3 条提到“交付被会议打断”。
- 多维表格：项目表里 A/B 两个项目都卡在“待确认需求”。
- 推断：当前瓶颈更像需求确认不足，而不是执行力不足。
```

详细规则见 `skill/references/context-connectors.md`。

## 设计原则

1. **本地优先**  
   默认记录在本地 JSON，不强制上传。

2. **长期理解**  
   记录越多，反馈越应该基于历史模式，而不是只总结当天。

3. **证据支撑**  
   建议要引用日期、标签、能量变化、重复卡点和目标偏移。

4. **上下文增强**  
   在用户授权后，结合知识库、文档和表格，让判断更贴近用户真实情况。

5. **温和但不迎合**  
   如果用户在逃避、发散或低效消耗，助手应该直接指出，并给可执行替代动作。

6. **目标导向**  
   每天的价值不是做了多少事，而是是否更接近目标。

7. **隐私保护**  
   不在提醒中暴露日记、收入、客户、情绪或个人细节。

## 不做什么

- 不做命运预测
- 不做医疗、心理治疗、投资建议
- 不把文化/五行表达放在主叙事
- 不默认上传私人记录
- 不鼓励公开真实日记数据
- 不在未授权时读取外部知识库或协作文档

## Roadmap

- [x] Codex Skill 基础版
- [x] 本地 JSON 记录
- [x] 每日复盘提示词
- [x] 周报草稿
- [x] 收入/支出/项目类型统计
- [x] 项目评估提示词
- [x] 项目工期、周期计划、资源缺口和启动条件追踪
- [x] 飞书多维表格项目管理字段映射
- [x] 能量走势和标签分布
- [x] 自动提醒方案
- [x] 知识库/飞书/多维表格/腾讯文档上下文连接规范
- [ ] 安装脚本
- [ ] Markdown 导出
- [ ] CSV 导入/导出
- [ ] 月报与季度复盘
- [ ] 更完整的数据可视化
- [ ] 可选 AI API 自动调用

## Privacy

请不要把真实日记、客户信息、手机号、地址、收入细节、API Key、访问令牌或私人截图提交到公开仓库。

仓库里的 `examples/sample-data.json` 是虚构示例数据。

## License

MIT

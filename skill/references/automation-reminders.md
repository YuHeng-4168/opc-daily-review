# Automation And Reminder Designs

## Reminder Principles

Good reminders are private, short, and action-oriented.

Use text like:

> 今天留一行复盘就够了：完成了什么，卡在哪里，明天先做什么？

Avoid exposing diary content, income, mood, health, or personal details in notifications.

## Codex Automation Pattern

When the environment supports automations, create:

1. Daily evening reminder, usually 21:30 local time.
2. Weekly review reminder, usually Sunday 20:30.
3. Optional morning one-action reminder, usually 08:30.

Automation prompt examples:

Daily:

> Remind me every day at 21:30 Asia/Shanghai to do my OPC daily review. Ask for: completed work, blocker, mood, energy, and tomorrow's one action.

Weekly:

> Every Sunday at 20:30 Asia/Shanghai, ask me to generate my OPC weekly report from this week's records.

## Local macOS launchd Pattern

Use launchd when the user wants a local-only reminder. Store logs in the user's chosen project folder.

Daily command example:

```bash
python3 /path/to/opc_review.py daily --data /path/to/opc-review.json
```

The command prints a prompt that can be pasted into Codex or another AI tool.

## GitHub Actions Pattern

Use GitHub Actions only for public/demo repositories without private journal content. For private logs, do not run them on public CI.

Recommended use:

- Generate sample weekly report from `examples/sample-data.json`.
- Validate the script.
- Do not commit real diary data.

## Reminder Cadence

| Reminder | Time | Purpose |
|---|---:|---|
| Morning one action | 08:30 | Commit to one thing |
| Daily review | 21:30 | Capture the day |
| Weekly report | Sunday 20:30 | Turn records into assets |

## Failure Recovery

If the user misses a day, do not shame them. Say:

> 断一天没关系，今天只补一句最重要的事实。

#!/usr/bin/env python3
"""Local-first OPC daily review helper.

Stores records in JSON, tracks streaks, and prints daily/weekly prompts.
It does not call external AI services; paste prompts into Codex or another AI.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean
from typing import Any


MOODS = {"开心", "平静", "焦虑", "疲惫", "低落", "兴奋"}


@dataclass
class Record:
    date: str
    content: str
    mood: str = "平静"
    energy: int = 6
    project: str = ""
    project_type: str = ""
    project_status: str = ""
    project_start: str = ""
    project_due: str = ""
    cycle_plan: str = ""
    completed_work: str = ""
    pending_work: str = ""
    ready_to_start: str = ""
    missing_resources: str = ""
    start_conditions: str = ""
    blocker: str = ""
    opportunity: str = ""
    income: float = 0
    income_type: str = ""
    expense: float = 0
    expense_type: str = ""
    target: str = ""
    tomorrow: str = ""
    tags: list[str] | None = None

    def normalized(self) -> dict[str, Any]:
        data = asdict(self)
        data["tags"] = data["tags"] or []
        return data


def today_text() -> str:
    return date.today().isoformat()


def load_data(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"version": 1, "records": []}
    return json.loads(path.read_text(encoding="utf-8"))


def save_data(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_tags(raw: str) -> list[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.replace("，", ",").split(",") if item.strip()]


def parse_day(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def streak(records: list[dict[str, Any]]) -> int:
    days = {item["date"] for item in records if item.get("date")}
    if not days:
        return 0
    current = date.today()
    count = 0
    while current.isoformat() in days:
        count += 1
        current -= timedelta(days=1)
    return count


def upsert_record(data: dict[str, Any], record: Record) -> None:
    records = data.setdefault("records", [])
    normalized = record.normalized()
    for idx, item in enumerate(records):
        if item.get("date") == record.date:
            records[idx] = normalized
            return
    records.append(normalized)
    records.sort(key=lambda item: item.get("date", ""))


def recent_records(data: dict[str, Any], days: int = 7) -> list[dict[str, Any]]:
    records = data.get("records", [])
    cutoff = date.today() - timedelta(days=days - 1)
    selected = []
    for item in records:
        try:
            if parse_day(item["date"]) >= cutoff:
                selected.append(item)
        except Exception:
            continue
    return selected


def format_record(item: dict[str, Any]) -> str:
    bits = [
        f"日期: {item.get('date', '')}",
        f"完成: {item.get('content', '')}",
        f"心情: {item.get('mood', '')}",
        f"能量: {item.get('energy', '')}/10",
    ]
    for key, label in [
        ("project", "项目"),
        ("project_type", "项目类型"),
        ("project_status", "项目状态"),
        ("project_start", "开始日期"),
        ("project_due", "截止日期"),
        ("cycle_plan", "周期计划"),
        ("completed_work", "已完成"),
        ("pending_work", "待完成"),
        ("ready_to_start", "准备启动"),
        ("missing_resources", "缺失资源"),
        ("start_conditions", "启动条件"),
        ("blocker", "卡点"),
        ("opportunity", "机会"),
        ("income", "收入"),
        ("income_type", "收入类型"),
        ("expense", "支出"),
        ("expense_type", "支出类型"),
        ("target", "目标"),
        ("tomorrow", "明日一件事"),
    ]:
        value = item.get(key)
        if value:
            bits.append(f"{label}: {value}")
    tags = item.get("tags") or []
    if tags:
        bits.append("标签: " + ", ".join(tags))
    return "\n".join(bits)


def daily_prompt(data: dict[str, Any]) -> str:
    records = data.get("records", [])
    latest = records[-1] if records else None
    if not latest:
        return (
            "请先添加今天的记录。最小格式：今天完成了什么、心情、能量、"
            "卡点、明天最重要的一件事。"
        )
    history = recent_records(data, 7)
    history_summary = "\n\n".join(format_record(item) for item in history[-7:])
    return f"""请用 OPC Daily Review 风格生成今日复盘。

要求：
1. 先写“今日回音”，具体看见我今天经历了什么。
2. 写“比昨天更进一步”：对比最近记录，指出我在哪件事上更清楚、更聚焦、更接近目标，或指出还没有进步。
3. 写“一个基于数据的洞察”：引用记录里的证据，比如能量变化、重复标签、重复卡点、目标偏移、未完成动作。
4. 最后写“明日一件事”，只给一个 10-30 分钟能做的小动作。
5. 不要无脑迎合；如果记录显示我在逃避、发散、低效消耗，请温和但直接指出，并给替代动作。
6. 不要医疗、投资、命运断言；五行/文化表达不要作为主叙事，除非用户明确要求。

最近记录：
{history_summary}
"""


def energy_bar(value: int) -> str:
    blocks = "▁▂▃▄▅▆▇█"
    if value <= 0:
        return "·"
    idx = max(0, min(len(blocks) - 1, round((value - 1) / 9 * (len(blocks) - 1))))
    return blocks[idx]


def trend_label(values: list[int]) -> str:
    if len(values) < 2:
        return "样本不足"
    diff = values[-1] - values[0]
    if diff >= 2:
        return "上升"
    if diff <= -2:
        return "下降"
    return "平稳"


def add_amount(bucket: dict[str, float], key: str, amount: float) -> None:
    if not key or not amount:
        return
    bucket[key] = bucket.get(key, 0.0) + amount


def money(value: float) -> str:
    return f"{value:.2f}"


def project_summary(records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    projects: dict[str, dict[str, Any]] = {}
    for item in records:
        name = str(item.get("project", "")).strip() or "未归类项目"
        entry = projects.setdefault(
            name,
            {
                "income": 0.0,
                "expense": 0.0,
                "count": 0,
                "types": {},
                "tags": {},
                "energy": [],
                "statuses": {},
                "start": "",
                "due": "",
                "cycle_plan": "",
                "completed": [],
                "pending": [],
                "ready": [],
                "missing": [],
                "conditions": [],
                "blockers": [],
                "latest_date": "",
            },
        )
        entry["income"] += float(item.get("income", 0) or 0)
        entry["expense"] += float(item.get("expense", 0) or 0)
        entry["count"] += 1
        ptype = str(item.get("project_type", "")).strip()
        if ptype:
            entry["types"][ptype] = entry["types"].get(ptype, 0) + 1
        status = str(item.get("project_status", "")).strip()
        if status:
            entry["statuses"][status] = entry["statuses"].get(status, 0) + 1
        for source_key, target_key in [
            ("completed_work", "completed"),
            ("pending_work", "pending"),
            ("ready_to_start", "ready"),
            ("missing_resources", "missing"),
            ("start_conditions", "conditions"),
            ("blocker", "blockers"),
        ]:
            value = str(item.get(source_key, "")).strip()
            if value:
                entry[target_key].append(value)
        for source_key, target_key in [
            ("project_start", "start"),
            ("project_due", "due"),
            ("cycle_plan", "cycle_plan"),
        ]:
            value = str(item.get(source_key, "")).strip()
            if value:
                entry[target_key] = value
        record_date = str(item.get("date", "")).strip()
        if record_date > entry["latest_date"]:
            entry["latest_date"] = record_date
        for tag in item.get("tags") or []:
            entry["tags"][tag] = entry["tags"].get(tag, 0) + 1
        energy = item.get("energy")
        if str(energy).isdigit():
            entry["energy"].append(int(energy))
    return projects


def days_until(value: str) -> str:
    if not value:
        return "未设置"
    try:
        diff = (parse_day(value) - date.today()).days
    except Exception:
        return "日期格式需为YYYY-MM-DD"
    if diff > 0:
        return f"剩余 {diff} 天"
    if diff == 0:
        return "今天到期"
    return f"已逾期 {-diff} 天"


def latest_items(values: list[str], limit: int = 3) -> str:
    deduped: list[str] = []
    for value in reversed(values):
        if value and value not in deduped:
            deduped.append(value)
        if len(deduped) >= limit:
            break
    return "；".join(reversed(deduped)) if deduped else "未记录"


def project_management_report(data: dict[str, Any], days: int = 30) -> str:
    selected = recent_records(data, days)
    if not selected:
        return f"最近 {days} 天还没有项目记录。"
    projects = project_summary(selected)
    ranked = sorted(projects.items(), key=lambda pair: pair[1]["latest_date"], reverse=True)
    lines = [
        f"# OPC 项目管理视图（最近 {days} 天）",
        "",
        f"- 项目数: {len(projects)}",
        f"- 记录条数: {len(selected)}",
    ]
    lines.extend(["", "## 项目看板", ""])
    for name, item in ranked:
        net = item["income"] - item["expense"]
        avg_energy = mean(item["energy"]) if item["energy"] else 0
        status = max(item["statuses"].items(), key=lambda pair: pair[1])[0] if item["statuses"] else "未标注"
        ptypes = ", ".join(sorted(item["types"].keys())) or "未标注类型"
        lines.extend([
            f"### {name}",
            "",
            f"- 状态: {status}",
            f"- 类型: {ptypes}",
            f"- 工期: {item['start'] or '未设置'} -> {item['due'] or '未设置'} ({days_until(item['due'])})",
            f"- 周期计划: {item['cycle_plan'] or '未记录'}",
            f"- 收入/支出/净额: {money(item['income'])} / {money(item['expense'])} / {money(net)}",
            f"- 记录次数/平均能量: {item['count']} / {avg_energy:.1f}",
            f"- 已完成: {latest_items(item['completed'])}",
            f"- 待完成: {latest_items(item['pending'])}",
            f"- 准备启动: {latest_items(item['ready'])}",
            f"- 缺失资源: {latest_items(item['missing'])}",
            f"- 启动条件: {latest_items(item['conditions'])}",
            f"- 主要卡点: {latest_items(item['blockers'])}",
            "",
        ])
    lines.extend([
        "## 项目推进提示词",
        "",
        "请基于以上项目管理视图，判断每个项目当前阶段是否清晰、工期是否健康、还缺什么资源/条件才能启动或推进，并给出每个项目下一步动作。建议要区分：立即推进、等待资源、需要澄清需求、降低优先级、暂停。",
    ])
    return "\n".join(lines)


def finance_report(data: dict[str, Any], days: int = 30) -> str:
    selected = recent_records(data, days)
    if not selected:
        return f"最近 {days} 天还没有记录。"
    total_income = sum(float(item.get("income", 0) or 0) for item in selected)
    total_expense = sum(float(item.get("expense", 0) or 0) for item in selected)
    income_types: dict[str, float] = {}
    expense_types: dict[str, float] = {}
    project_types: dict[str, int] = {}
    for item in selected:
        add_amount(income_types, str(item.get("income_type", "")).strip() or "未分类收入", float(item.get("income", 0) or 0))
        add_amount(expense_types, str(item.get("expense_type", "")).strip() or "未分类支出", float(item.get("expense", 0) or 0))
        ptype = str(item.get("project_type", "")).strip()
        if ptype:
            project_types[ptype] = project_types.get(ptype, 0) + 1

    projects = project_summary(selected)
    ranked_projects = sorted(
        projects.items(),
        key=lambda pair: (pair[1]["income"] - pair[1]["expense"], pair[1]["income"]),
        reverse=True,
    )
    lines = [
        f"# OPC 经营统计（最近 {days} 天）",
        "",
        f"- 总收入: {money(total_income)}",
        f"- 总支出: {money(total_expense)}",
        f"- 净现金流: {money(total_income - total_expense)}",
        f"- 记录条数: {len(selected)}",
    ]
    if income_types:
        lines.extend(["", "## 收入类型", ""])
        for name, amount in sorted(income_types.items(), key=lambda pair: -pair[1]):
            lines.append(f"- {name}: {money(amount)}")
    if expense_types:
        lines.extend(["", "## 支出类型", ""])
        for name, amount in sorted(expense_types.items(), key=lambda pair: -pair[1]):
            lines.append(f"- {name}: {money(amount)}")
    if project_types:
        lines.extend(["", "## 项目类型分布", ""])
        for name, count in sorted(project_types.items(), key=lambda pair: (-pair[1], pair[0])):
            lines.append(f"- {name} {'█' * count} {count}")
    lines.extend(["", "## 项目表现", ""])
    for name, item in ranked_projects:
        profit = item["income"] - item["expense"]
        avg_energy = mean(item["energy"]) if item["energy"] else 0
        ptypes = ", ".join(sorted(item["types"].keys())) or "未标注类型"
        lines.append(
            f"- {name}: 收入 {money(item['income'])}, 支出 {money(item['expense'])}, "
            f"净额 {money(profit)}, 记录 {item['count']} 次, 平均能量 {avg_energy:.1f}, 类型 {ptypes}"
        )
    lines.extend([
        "",
        "## 项目评估提示词",
        "",
        "请基于以上经营统计，评估哪些项目值得继续加码、哪些项目需要降级或停止。评估维度：收入、支出、净现金流、能量消耗、项目类型、重复卡点、是否接近当前目标。不要只看收入，要指出低回报消耗和下一步验证动作。",
    ])
    return "\n".join(lines)


def weekly_report(data: dict[str, Any]) -> str:
    selected = recent_records(data, 7)
    if not selected:
        return "最近 7 天还没有记录。"
    energies = [int(item.get("energy", 0)) for item in selected if str(item.get("energy", "")).isdigit()]
    income = sum(float(item.get("income", 0) or 0) for item in selected)
    expense = sum(float(item.get("expense", 0) or 0) for item in selected)
    projects = project_summary(selected)
    tags: dict[str, int] = {}
    for item in selected:
        for tag in item.get("tags") or []:
            tags[tag] = tags.get(tag, 0) + 1
    top_tags = sorted(tags.items(), key=lambda pair: (-pair[1], pair[0]))[:5]
    repeated_blockers: dict[str, int] = {}
    for item in selected:
        blocker = str(item.get("blocker", "")).strip()
        if blocker:
            repeated_blockers[blocker] = repeated_blockers.get(blocker, 0) + 1
    top_blockers = sorted(repeated_blockers.items(), key=lambda pair: (-pair[1], pair[0]))[:3]
    lines = [
        "# OPC 周报草稿",
        "",
        f"- 记录天数: {len(selected)}",
        f"- 连续记录: {streak(data.get('records', []))} 天",
    ]
    if energies:
        lines.append(f"- 平均能量: {mean(energies):.1f}/10")
        lines.append(f"- 能量走势: {''.join(energy_bar(value) for value in energies)} ({trend_label(energies)})")
    if income or expense:
        lines.append(f"- 收入/支出/净额: {income:.2f} / {expense:.2f} / {income - expense:.2f}")
    if projects:
        profitable = sorted(projects.items(), key=lambda pair: pair[1]["income"] - pair[1]["expense"], reverse=True)[:3]
        lines.append("- 项目净额Top: " + ", ".join(f"{name}({money(item['income'] - item['expense'])})" for name, item in profitable))
    if top_tags:
        lines.append("- 高频标签: " + ", ".join(f"{name}({count})" for name, count in top_tags))
        lines.extend(["", "## 标签分布", ""])
        for name, count in top_tags:
            lines.append(f"- {name} {'█' * count} {count}")
    if top_blockers:
        lines.extend(["", "## 重复卡点", ""])
        for blocker, count in top_blockers:
            lines.append(f"- {blocker} ({count})")
    lines.extend(["", "## 本周记录", ""])
    for item in selected:
        lines.append(f"- {item.get('date')}: {item.get('content')} ({item.get('mood')}, {item.get('energy')}/10)")
    lines.extend([
        "",
        "## 给 AI 的周报提示词",
        "",
        "请基于上面的记录，生成一份 OPC 周报：本周完成、能量与情绪、经营进展、一个明显进步、一个风险提醒、下周三件事、可复制发布版。",
    ])
    return "\n".join(lines)


def cmd_init(args: argparse.Namespace) -> None:
    path = Path(args.data)
    if path.exists() and not args.force:
        raise SystemExit(f"Data file already exists: {path}")
    save_data(path, {"version": 1, "records": []})
    print(f"Initialized {path}")


def cmd_add(args: argparse.Namespace) -> None:
    if args.energy < 1 or args.energy > 10:
        raise SystemExit("--energy must be between 1 and 10")
    data_path = Path(args.data)
    data = load_data(data_path)
    record = Record(
        date=args.date,
        content=args.content,
        mood=args.mood,
        energy=args.energy,
        project=args.project,
        project_type=args.project_type,
        project_status=args.project_status,
        project_start=args.project_start,
        project_due=args.project_due,
        cycle_plan=args.cycle_plan,
        completed_work=args.completed_work,
        pending_work=args.pending_work,
        ready_to_start=args.ready_to_start,
        missing_resources=args.missing_resources,
        start_conditions=args.start_conditions,
        blocker=args.blocker,
        opportunity=args.opportunity,
        income=args.income,
        income_type=args.income_type,
        expense=args.expense,
        expense_type=args.expense_type,
        target=args.target,
        tomorrow=args.tomorrow,
        tags=parse_tags(args.tags),
    )
    upsert_record(data, record)
    save_data(data_path, data)
    print(f"Saved {record.date}. Current streak: {streak(data['records'])} day(s).")


def cmd_daily(args: argparse.Namespace) -> None:
    print(daily_prompt(load_data(Path(args.data))))


def cmd_weekly(args: argparse.Namespace) -> None:
    print(weekly_report(load_data(Path(args.data))))


def cmd_finance(args: argparse.Namespace) -> None:
    print(finance_report(load_data(Path(args.data)), args.days))


def cmd_projects(args: argparse.Namespace) -> None:
    print(project_management_report(load_data(Path(args.data)), args.days))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="OPC daily review helper")
    sub = parser.add_subparsers(required=True)

    init = sub.add_parser("init", help="create an empty data file")
    init.add_argument("--data", required=True)
    init.add_argument("--force", action="store_true")
    init.set_defaults(func=cmd_init)

    add = sub.add_parser("add", help="add or replace one daily record")
    add.add_argument("--data", required=True)
    add.add_argument("--date", default=today_text())
    add.add_argument("--content", required=True)
    add.add_argument("--mood", default="平静")
    add.add_argument("--energy", type=int, default=6)
    add.add_argument("--project", default="")
    add.add_argument("--project-type", default="")
    add.add_argument("--project-status", default="")
    add.add_argument("--project-start", default="")
    add.add_argument("--project-due", default="")
    add.add_argument("--cycle-plan", default="")
    add.add_argument("--completed-work", default="")
    add.add_argument("--pending-work", default="")
    add.add_argument("--ready-to-start", default="")
    add.add_argument("--missing-resources", default="")
    add.add_argument("--start-conditions", default="")
    add.add_argument("--blocker", default="")
    add.add_argument("--opportunity", default="")
    add.add_argument("--income", type=float, default=0)
    add.add_argument("--income-type", default="")
    add.add_argument("--expense", type=float, default=0)
    add.add_argument("--expense-type", default="")
    add.add_argument("--target", default="")
    add.add_argument("--tomorrow", default="")
    add.add_argument("--tags", default="")
    add.set_defaults(func=cmd_add)

    daily = sub.add_parser("daily", help="print a daily AI prompt")
    daily.add_argument("--data", required=True)
    daily.set_defaults(func=cmd_daily)

    weekly = sub.add_parser("weekly", help="print a weekly report draft")
    weekly.add_argument("--data", required=True)
    weekly.set_defaults(func=cmd_weekly)

    finance = sub.add_parser("finance", help="print income, expense, project, and evaluation stats")
    finance.add_argument("--data", required=True)
    finance.add_argument("--days", type=int, default=30)
    finance.set_defaults(func=cmd_finance)

    projects = sub.add_parser("projects", help="print project schedule, work, resource, and readiness view")
    projects.add_argument("--data", required=True)
    projects.add_argument("--days", type=int, default=30)
    projects.set_defaults(func=cmd_projects)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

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
    blocker: str = ""
    opportunity: str = ""
    income: float = 0
    expense: float = 0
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
        ("blocker", "卡点"),
        ("opportunity", "机会"),
        ("income", "收入"),
        ("expense", "支出"),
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


def weekly_report(data: dict[str, Any]) -> str:
    selected = recent_records(data, 7)
    if not selected:
        return "最近 7 天还没有记录。"
    energies = [int(item.get("energy", 0)) for item in selected if str(item.get("energy", "")).isdigit()]
    income = sum(float(item.get("income", 0) or 0) for item in selected)
    expense = sum(float(item.get("expense", 0) or 0) for item in selected)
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
        lines.append(f"- 收入/支出: {income:.2f} / {expense:.2f}")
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
        blocker=args.blocker,
        opportunity=args.opportunity,
        income=args.income,
        expense=args.expense,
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
    add.add_argument("--blocker", default="")
    add.add_argument("--opportunity", default="")
    add.add_argument("--income", type=float, default=0)
    add.add_argument("--expense", type=float, default=0)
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

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

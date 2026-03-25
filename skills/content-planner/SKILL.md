---
name: content-planner
description: Plans, schedules, and tracks Instagram content for Troy VEX Robotics. Use this skill when the user asks to "plan content", "generate a content calendar", "what should I post this week", "schedule posts", "suggest post ideas", "show me the content plan", or anything about organizing or scheduling future posts. Also use when the user wants to see what's been posted vs pending vs approved. Maintains a CSV content calendar and a post log.
---

# Content Planner Skill

Manages the content calendar and post log for Troy VEX Robotics Instagram.

## File Locations

```
~/troy_vex_marketing/
├── content_calendar.csv     ← scheduled future posts
├── post_log.csv             ← record of all generated/posted content
└── ready_to_post/           ← staged posts awaiting review
```

## content_calendar.csv Schema

```csv
date,day,series,topic_slug,title,brief,status
2026-03-25,Tuesday,hot-girls-guide,hgg-vex-basics,"Hot Girl's Guide to VEX Basics","Explainer for brand new members: what VEX is, game structure, robot types",planned
2026-03-27,Thursday,red-flag-green-flag,rfgf-drivetrain,"Red Flag or Green Flag: Drivetrain Choices","8 common drivetrain decisions rated red/green with reasoning",planned
```

**Status values**: `planned` → `generated` → `approved` → `posted`

## post_log.csv Schema

```csv
date_generated,date_posted,series,slug,folder_path,caption_preview,status,notes
```

## Content Series & Cadence

Post 3x/week. Rotate through series:

| Series Key | Display Name | Cadence | Audience |
|------------|-------------|---------|----------|
| `hot-girls-guide` | Hot Girl's Guide to ___ | Weekly | General / new audience |
| `red-flag-green-flag` | Red Flag or Green Flag? | Biweekly | Enthusiasts |
| `villain-era` | Villain Era: Debugging | Monthly | Technical members |
| `explain-it` | Explain It Like I'm 5 | Biweekly | Parents / sponsors |
| `build-diaries` | Build Season Diaries | Weekly during season | Community |
| `stem-vex` | STEM × VEX | Biweekly | Students |

## 4-Week Rolling Calendar Template

```python
CALENDAR_TEMPLATE = [
    # Week 1
    {"week": 1, "day": "Monday",    "series": "hot-girls-guide",    "topic": "VEX Basics 101"},
    {"week": 1, "day": "Wednesday", "series": "red-flag-green-flag", "topic": "Drivetrain Choices"},
    {"week": 1, "day": "Friday",    "series": "explain-it",          "topic": "What is VEX?"},
    # Week 2
    {"week": 2, "day": "Monday",    "series": "build-diaries",       "topic": "Day 1 Energy"},
    {"week": 2, "day": "Wednesday", "series": "stem-vex",            "topic": "Newton's Laws in Robotics"},
    {"week": 2, "day": "Friday",    "series": "hot-girls-guide",     "topic": "Writing Autonomous Code"},
    # Week 3
    {"week": 3, "day": "Monday",    "series": "villain-era",         "topic": "When the Robot Dies at Comp"},
    {"week": 3, "day": "Wednesday", "series": "red-flag-green-flag", "topic": "Programming Habits"},
    {"week": 3, "day": "Friday",    "series": "explain-it",          "topic": "What is PID?"},
    # Week 4
    {"week": 4, "day": "Monday",    "series": "stem-vex",            "topic": "Gear Ratios = AP Physics"},
    {"week": 4, "day": "Wednesday", "series": "build-diaries",       "topic": "Competition Day Rituals"},
    {"week": 4, "day": "Friday",    "series": "hot-girls-guide",     "topic": "Scouting at Tournaments"},
]
```

## Code Pattern: Generate Calendar CSV

```python
import csv, datetime, os

def generate_calendar(start_date_str, output_path="~/troy_vex_marketing/content_calendar.csv"):
    output_path = os.path.expanduser(output_path)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    start = datetime.date.fromisoformat(start_date_str)
    rows = []
    
    for entry in CALENDAR_TEMPLATE:
        # Calculate actual date: week offset + day of week
        week_offset = (entry["week"] - 1) * 7
        base = start + datetime.timedelta(days=week_offset)
        # Find the right weekday
        days = {"Monday": 0, "Wednesday": 2, "Friday": 4}
        target_dow = days[entry["day"]]
        delta = (target_dow - base.weekday()) % 7
        post_date = base + datetime.timedelta(days=delta)
        
        slug = entry["series"] + "-" + entry["topic"].lower().replace(" ","").replace("'","")[:20]
        rows.append({
            "date": post_date.isoformat(),
            "day": entry["day"],
            "series": entry["series"],
            "topic_slug": slug,
            "title": f"{entry['series'].replace('-',' ').title()}: {entry['topic']}",
            "brief": f"Create a carousel about: {entry['topic']}",
            "status": "planned"
        })
    
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["date","day","series","topic_slug","title","brief","status"])
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"✅ Calendar written: {output_path} ({len(rows)} posts planned)")
    return rows
```

## Code Pattern: Read Next Planned Post

```python
def get_next_post(calendar_path="~/troy_vex_marketing/content_calendar.csv"):
    import csv, os
    path = os.path.expanduser(calendar_path)
    if not os.path.exists(path):
        return None
    with open(path) as f:
        for row in csv.DictReader(f):
            if row["status"] == "planned":
                return row
    return None
```

## Code Pattern: Mark Post as Generated

```python
def mark_post_status(slug, new_status, calendar_path="~/troy_vex_marketing/content_calendar.csv"):
    import csv, os
    path = os.path.expanduser(calendar_path)
    rows = []
    with open(path) as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if row["topic_slug"] == slug:
            row["status"] = new_status
    fieldnames = ["date","day","series","topic_slug","title","brief","status"]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"✅ Marked {slug} as {new_status}")
```

## Showing the Calendar

When asked to show the calendar, display it as a clean table in the chat:

```
DATE        DAY        SERIES              TITLE                      STATUS
──────────────────────────────────────────────────────────────────────────────
2026-03-25  Tuesday   hot-girls-guide     Hot Girl's Guide: VEX...   ✅ posted
2026-03-27  Thursday  red-flag-green-flag Red Flag/Green Flag: ...   🟡 approved
2026-03-30  Monday    explain-it          Explain It Like I'm 5: ... ⚪ planned
```

Status icons: `✅ posted` · `🟡 approved` · `🔵 generated` · `⚪ planned`

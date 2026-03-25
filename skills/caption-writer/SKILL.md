---
name: caption-writer
description: Writes Instagram captions and hashtag sets for Troy VEX Robotics posts. Use this skill whenever a carousel or post has been generated and needs a caption, OR when the user asks to "write a caption", "generate hashtags", "write the copy for", or "draft the post text". Always run this after carousel-generator completes. Writes output to caption.txt and hashtags.txt in the post's review folder.
---

# Caption Writer Skill

Writes a full Instagram caption and hashtag set for each post, saved as `caption.txt` and `hashtags.txt` in the post's review folder.

## Voice Guidelines

- **Tone**: Confident, conversational, slightly edgy — like a smart teammate who happens to build robots
- **Energy**: Knowt-style (@getknowt) meets robotics culture — educational but never textbook
- **Gen Z friendly**: Punchy sentences. No corporate speak. Occasional emoji (max 4 per caption)
- **Never use**: "Dive in", "Unlock your potential", "Exciting journey", "Let's get started"

## Caption Formula

```
[HOOK LINE]
One bold sentence. Matches the carousel cover energy.
Max 12 words. Ends with a period or emoji, not a question mark.

[BLANK LINE]

[BODY — 2 to 4 sentences]
Expand the hook. What will they learn? Why does it matter?
Each sentence stands alone. Short. Direct.
Reference the carousel: "Swipe through →" or "All 8 slides inside 👆"

[BLANK LINE]

[CTA — 1 line]
Choose one:
  • "Save this for build season. 🔖"
  • "Tag your build team 👇"
  • "Drop a 🔧 if this helped"
  • "Send this to your coach"
  • "Which slide hit different? Comment below"
```

## Hashtag Sets by Series

Always combine: **5 core tags** + **4 series tags** + **4 reach tags** = ~13 total

### Core tags (always include)
```
#TroyVEX #TroyRobotics #VEXRobotics #VRC #BuildSeason
```

### Series-specific tags
| Series | Tags |
|--------|------|
| Hot Girl's Guide | #HotGirlSTEM #GirlsInSTEM #WomenInEngineering #STEMGirls |
| Red Flag / Green Flag | #RoboticsTips #VEXTips #EngineeringMindset #RoboticsLife |
| Villain Era / Debugging | #RoboticsLife #DebugLife #CodingLife #BuildSeason |
| Explain It Like I'm 5 | #LearnRobotics #STEMEducation #RoboticsForBeginners #TechExplained |
| Build Season Diaries | #BuildSeason #RoboticsTeam #VEXComp #STEMLife |
| STEM × VEX | #STEMEducation #APPhysics #APComputerScience #EngineeringStudents |

### Reach tags (rotate, pick 4)
```
#HighSchoolRobotics #STEMKids #FutureEngineer #RoboticsClub
#CompetitiveRobotics #VEXOverUnder #TeamworkChallenge #EngineeringLife
```

## Output Files

### caption.txt
```
[Full caption text exactly as it should be pasted into Instagram]
```

### hashtags.txt
```
[All hashtags on one line, space-separated, ready to paste]
```

## Code Pattern

```python
def write_caption_files(folder, hook, body_sentences, cta, series, custom_hashtags=None):
    """
    folder: path to ready_to_post/YYYY-MM-DD_slug/
    hook: str — one punchy opening line
    body_sentences: list[str] — 2-4 sentences
    cta: str — the call to action line
    series: str — series name for hashtag selection
    """
    import os

    CORE = "#TroyVEX #TroyRobotics #VEXRobotics #VRC #BuildSeason"

    SERIES_TAGS = {
        "hot-girls-guide": "#HotGirlSTEM #GirlsInSTEM #WomenInEngineering #STEMGirls",
        "red-flag-green-flag": "#RoboticsTips #VEXTips #EngineeringMindset #RoboticsLife",
        "villain-era": "#RoboticsLife #DebugLife #CodingLife #BuildSeason",
        "explain-it": "#LearnRobotics #STEMEducation #RoboticsForBeginners #TechExplained",
        "build-diaries": "#BuildSeason #RoboticsTeam #VEXComp #STEMLife",
        "stem-vex": "#STEMEducation #APPhysics #APComputerScience #EngineeringStudents",
    }
    REACH = "#HighSchoolRobotics #STEMKids #FutureEngineer #RoboticsClub"

    body = "\n".join(body_sentences)
    caption = f"{hook}\n\n{body}\n\n{cta}"

    series_key = series.lower().replace(" ", "-").replace("'", "")
    series_tags = SERIES_TAGS.get(series_key, "#RoboticsLife #VEXRobotics #STEMEducation #EngineeringLife")
    hashtags = f"{CORE} {series_tags} {REACH}"
    if custom_hashtags:
        hashtags += " " + " ".join(custom_hashtags)

    with open(os.path.join(folder, "caption.txt"), "w") as f:
        f.write(caption + "\n")

    with open(os.path.join(folder, "hashtags.txt"), "w") as f:
        f.write(hashtags + "\n")

    print(f"✅ Caption and hashtags written to {folder}")
    print(f"\n--- CAPTION PREVIEW ---\n{caption}\n")
    print(f"--- HASHTAGS ---\n{hashtags}\n")
```

---
name: carousel-generator
description: Generates styled Instagram carousel PDFs AND exports each slide as an individual PNG, organized into a dated review folder. Use this skill whenever the user asks to create a carousel, generate slides, make an Instagram post, produce a guide, or create any multi-slide visual content for Troy VEX Robotics social media. Also triggers for phrases like "make a post about X", "generate the [series name] carousel", or "create content about [topic]". This skill handles ALL visual output — never write ad-hoc reportlab code when this skill is available.
---

# Carousel Generator Skill

Produces one complete Instagram carousel: a multi-page PDF + individual slide PNGs, organized into a timestamped review folder under `~/troy_vex_marketing/ready_to_post/`.

## Brand Palette

```python
TROY_RED    = "#C8102E"   # Dominant brand color
TROY_GOLD   = "#FFD700"   # Accent / highlight
TROY_BLACK  = "#0D0D0D"   # Background / text
TROY_WHITE  = "#FFFFFF"   # Text / clean space
TROY_DARK   = "#1A1A1A"   # Slide backgrounds (slightly off-black)
TROY_CRIMSON= "#8B0000"   # Deep red for gradients/borders
```

## Canvas Spec

- **Size**: 1080 × 1080 px (square, Instagram standard)
- **ReportLab units**: 1 pt = 1/72 inch → use `(1080/72)` inch canvas = 15 inch square
- **All measurements** in points (1080pt × 1080pt canvas)
- **Safe zone**: 60pt margin on all sides

## Slide Layout Templates

### COVER (Slide 1)
```
Background: TROY_BLACK solid fill
Top accent bar: TROY_RED, full width, 12pt tall, at y=968
Bottom accent bar: TROY_GOLD, full width, 6pt tall, at y=0

Series label: TROY_GOLD, Helvetica-Bold, 28pt, centered, y=820
Main title: TROY_WHITE, Helvetica-Bold, 72pt, centered, y=680 (wrap if long)
Subtitle: TROY_RED, Helvetica-BoldOblique, 32pt, centered, y=580
Emoji/icon line: TROY_WHITE, 36pt, centered, y=500
Team tag: TROY_GOLD, Helvetica, 22pt, centered, y=80
```

### CONTENT (Slides 2–7)
```
Background: TROY_DARK
Left border bar: TROY_RED, 10pt wide, full height
Top-right corner accent: TROY_GOLD filled rectangle, 80×80pt

Slide number: TROY_GOLD, Helvetica-Bold, 18pt, top-right (x=950, y=1020)
Title: TROY_WHITE, Helvetica-Bold, 48pt, x=90, y=900 (wrap at 900pt width)
Divider line: TROY_RED, 3pt thick, x=90 to x=990, y=860
Body text: TROY_WHITE, Helvetica, 32pt, x=90, y=830, max_width=900, leading=42
Callout box (if present): TROY_RED bg, TROY_WHITE text, Helvetica-Bold, 28pt,
  positioned at bottom 200pt of slide
```

### STAT / CALLOUT (Optional variant)
```
Background: TROY_RED
Large stat: TROY_WHITE, Helvetica-Bold, 120pt, centered vertically
Label: TROY_GOLD, Helvetica-BoldOblique, 36pt, below stat
Context: TROY_WHITE, Helvetica, 26pt, centered, below label
```

### CTA (Final slide)
```
Background: TROY_BLACK
Top bar: TROY_GOLD, full width, 8pt
Large emoji: centered, y=700, 72pt
Main CTA text: TROY_WHITE, Helvetica-Bold, 48pt, centered, y=580
Secondary text: TROY_GOLD, Helvetica-BoldOblique, 30pt, centered, y=500
Team branding: TROY_RED, Helvetica-Bold, 24pt, centered, y=80
Bottom bar: TROY_RED, full width, 8pt, at y=0
```

## Python Generation Workflow

### 1. Install dependencies (run once)
```bash
pip install reportlab pdf2image pillow --break-system-packages -q
sudo apt-get install -y poppler-utils -q
```

### 2. Directory structure
```
~/troy_vex_marketing/
├── ready_to_post/
│   └── YYYY-MM-DD_slug/          ← one folder per post
│       ├── carousel.pdf           ← full carousel
│       ├── slide_01_cover.png
│       ├── slide_02.png
│       ├── ...
│       ├── caption.txt
│       └── hashtags.txt
└── content_calendar.csv
```

### 3. Code pattern
```python
import os, datetime
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from pdf2image import convert_from_path

# ── Setup ──────────────────────────────────────────────────────────────────
TROY_RED    = HexColor("#C8102E")
TROY_GOLD   = HexColor("#FFD700")
TROY_BLACK  = HexColor("#0D0D0D")
TROY_WHITE  = HexColor("#FFFFFF")
TROY_DARK   = HexColor("#1A1A1A")
TROY_CRIMSON= HexColor("#8B0000")

SIZE = 1080  # points

slug = "hot-girls-guide-pid"  # kebab-case topic slug
date_str = datetime.date.today().isoformat()
folder = os.path.expanduser(f"~/troy_vex_marketing/ready_to_post/{date_str}_{slug}")
os.makedirs(folder, exist_ok=True)
pdf_path = os.path.join(folder, "carousel.pdf")

c = canvas.Canvas(pdf_path, pagesize=(SIZE, SIZE))

def draw_cover(c, series_label, title_line1, title_line2, subtitle, team_tag):
    # Background
    c.setFillColor(TROY_BLACK); c.rect(0,0,SIZE,SIZE,fill=1,stroke=0)
    # Top bar
    c.setFillColor(TROY_RED); c.rect(0, SIZE-12, SIZE, 12, fill=1, stroke=0)
    # Bottom bar
    c.setFillColor(TROY_GOLD); c.rect(0, 0, SIZE, 6, fill=1, stroke=0)
    # Series label
    c.setFillColor(TROY_GOLD); c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(SIZE/2, 820, series_label)
    # Title
    c.setFillColor(TROY_WHITE); c.setFont("Helvetica-Bold", 68)
    c.drawCentredString(SIZE/2, 700, title_line1)
    if title_line2:
        c.drawCentredString(SIZE/2, 620, title_line2)
    # Subtitle
    c.setFillColor(TROY_RED); c.setFont("Helvetica-BoldOblique", 30)
    c.drawCentredString(SIZE/2, 520, subtitle)
    # Team tag
    c.setFillColor(TROY_GOLD); c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(SIZE/2, 80, team_tag)
    c.showPage()

def draw_content_slide(c, slide_num, title, body_lines, callout=None):
    c.setFillColor(TROY_DARK); c.rect(0,0,SIZE,SIZE,fill=1,stroke=0)
    # Left border
    c.setFillColor(TROY_RED); c.rect(0,0,10,SIZE,fill=1,stroke=0)
    # Gold corner accent
    c.setFillColor(TROY_GOLD); c.rect(SIZE-80, SIZE-80, 80, 80, fill=1, stroke=0)
    # Slide number
    c.setFillColor(TROY_GOLD); c.setFont("Helvetica-Bold", 20)
    c.drawRightString(SIZE-30, SIZE-40, f"{slide_num:02d}")
    # Title
    c.setFillColor(TROY_WHITE); c.setFont("Helvetica-Bold", 46)
    c.drawString(90, 900, title)
    # Divider
    c.setStrokeColor(TROY_RED); c.setLineWidth(3)
    c.line(90, 865, SIZE-90, 865)
    # Body
    c.setFillColor(TROY_WHITE); c.setFont("Helvetica", 30)
    y = 820
    for line in body_lines:
        c.drawString(90, y, line)
        y -= 44
    # Callout
    if callout:
        c.setFillColor(TROY_RED); c.rect(90, 60, SIZE-180, 90, fill=1, stroke=0)
        c.setFillColor(TROY_WHITE); c.setFont("Helvetica-Bold", 26)
        c.drawCentredString(SIZE/2, 95, callout)
    c.showPage()

def draw_cta(c, emoji, main_text, sub_text, team_tag):
    c.setFillColor(TROY_BLACK); c.rect(0,0,SIZE,SIZE,fill=1,stroke=0)
    c.setFillColor(TROY_GOLD); c.rect(0, SIZE-8, SIZE, 8, fill=1, stroke=0)
    c.setFillColor(TROY_RED); c.rect(0, 0, SIZE, 8, fill=1, stroke=0)
    c.setFont("Helvetica", 80); c.setFillColor(TROY_WHITE)
    c.drawCentredString(SIZE/2, 700, emoji)
    c.setFillColor(TROY_WHITE); c.setFont("Helvetica-Bold", 46)
    c.drawCentredString(SIZE/2, 580, main_text)
    c.setFillColor(TROY_GOLD); c.setFont("Helvetica-BoldOblique", 30)
    c.drawCentredString(SIZE/2, 500, sub_text)
    c.setFillColor(TROY_RED); c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(SIZE/2, 80, team_tag)
    c.showPage()

# ── Call your draw functions here, then: ──────────────────────────────────
c.save()

# ── Export individual PNGs ─────────────────────────────────────────────────
images = convert_from_path(pdf_path, dpi=150, size=(1080, 1080))
for i, img in enumerate(images):
    label = "cover" if i == 0 else ("cta" if i == len(images)-1 else f"{i+1:02d}")
    img.save(os.path.join(folder, f"slide_{i+1:02d}_{label}.png"), "PNG")

print(f"✅ Carousel ready: {folder}")
print(f"   {len(images)} slides exported as individual PNGs")
```

### 4. Text wrapping helper
```python
def wrap_text(text, max_chars=32):
    """Split text into lines at word boundaries."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        if len(current) + len(word) + 1 <= max_chars:
            current = (current + " " + word).strip()
        else:
            if current: lines.append(current)
            current = word
    if current: lines.append(current)
    return lines
```

## Output Checklist

Before finishing, verify:
- [ ] PDF saved to `ready_to_post/YYYY-MM-DD_slug/carousel.pdf`
- [ ] Individual PNGs exported (one per slide)
- [ ] `caption.txt` written to same folder
- [ ] `hashtags.txt` written to same folder
- [ ] Print summary of what was generated
- [ ] Tell the user: "Ready for your review in `ready_to_post/YYYY-MM-DD_slug/`. Download the folder, approve, then upload slides in order to Instagram."

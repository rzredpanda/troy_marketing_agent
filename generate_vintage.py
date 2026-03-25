"""
Vintage-aesthetic Instagram carousel — "What is VEX?"
Palette: Teal / Cream / Black / Silver  (typeui.sh vintage design system)
8 slides: Cover · Sport · Engineering · Strategy · Community · Code · Competitive · CTA
"""

import os, datetime, tempfile
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import fitz  # pymupdf — no poppler needed on Windows
from PIL import Image, ImageDraw

# ── Palette ──────────────────────────────────────────────────────────────────
TEAL    = HexColor("#008080")
TEAL_D  = HexColor("#005F5F")
SILVER  = HexColor("#C0C0C0")
CREAM   = HexColor("#F5F0E8")
CREAM_D = HexColor("#E8E0D0")
BLACK   = HexColor("#111111")
WHITE   = HexColor("#FFFFFF")

SIZE = 1080
M    = 60

# ── Asset paths ───────────────────────────────────────────────────────────────
BASE    = os.path.join(os.path.dirname(__file__), "assets", "images")
P_TEAM  = os.path.join(BASE, "5X9A5831.JPG")   # full team at nationals
P_FIELD = os.path.join(BASE, "5X9A4862.jpg")   # students at field
P_ROBOT = os.path.join(BASE, "5X9A5043.JPG")   # focused on robot
P_CROWD = os.path.join(BASE, "5X9A5626.JPG")   # cadets in stands
P_CHAMP = os.path.join(BASE, "TC.jpg")          # tournament champion

# ── Output ────────────────────────────────────────────────────────────────────
slug     = "vintage-what-is-vex"
date_str = datetime.date.today().isoformat()
folder   = os.path.join(os.path.dirname(__file__), "ready_to_post", f"{date_str}_{slug}")
os.makedirs(folder, exist_ok=True)
pdf_path = os.path.join(folder, "carousel.pdf")

c    = canvas.Canvas(pdf_path, pagesize=(SIZE, SIZE))
_tmp = []   # temp files to clean up

# ── Image helpers ─────────────────────────────────────────────────────────────

def _save(img):
    t = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
    img.save(t.name, "JPEG", quality=92); t.close()
    _tmp.append(t.name); return t.name

def _crop(path, w, h, v=0):
    img = Image.open(path).convert("RGB")
    iw, ih = img.size
    sc = max(w / iw, h / ih)
    nw, nh = int(iw * sc), int(ih * sc)
    img = img.resize((nw, nh), Image.LANCZOS)
    l = (nw - w) // 2
    t = max(0, min((nh - h) // 2 + v, nh - h))
    return img.crop((l, t, l + w, t + h))

def mk_photo(path, w=SIZE, h=SIZE, desat=0.65, tint_rgb=(245, 240, 232), tint_a=140, v=0):
    """Desaturate + colour-tint a photo. Returns temp JPEG path."""
    img  = _crop(path, w, h, v)
    gray = img.convert("L").convert("RGB")
    img  = Image.blend(img, gray, desat)
    ov   = Image.new("RGB", (w, h), tint_rgb)
    msk  = Image.new("L",   (w, h), tint_a)
    img.paste(ov, mask=msk)
    return _save(img)

def mk_halftone(bg=(0, 128, 128), dot=(0, 80, 80), sp=28, r=4, w=SIZE, h=SIZE):
    """Halftone dot-grid background. Returns temp JPEG path."""
    img  = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)
    for x in range(0, w + sp, sp):
        for y in range(0, h + sp, sp):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=dot)
    return _save(img)

# ── Draw helpers ──────────────────────────────────────────────────────────────

def bg(color):
    c.setFillColor(color); c.rect(0, 0, SIZE, SIZE, fill=1, stroke=0)

def txt(text, x, y, font="Helvetica-Bold", size=32, color=BLACK, align="left"):
    c.setFillColor(color); c.setFont(font, size)
    if   align == "center": c.drawCentredString(x, y, text)
    elif align == "right":  c.drawRightString(x, y, text)
    else:                   c.drawString(x, y, text)

def rule(y, x1=M, x2=SIZE - M, color=BLACK, w=2):
    c.setStrokeColor(color); c.setLineWidth(w); c.line(x1, y, x2, y)

def stamp(text, x, y, bg_c=TEAL, fg=WHITE, size=20, pad=12):
    c.setFont("Helvetica-Bold", size)
    sw = c.stringWidth(text, "Helvetica-Bold", size) + pad * 2
    c.setFillColor(bg_c); c.rect(x, y - 4, sw, size + 10, fill=1, stroke=0)
    c.setFillColor(fg);   c.drawString(x + pad, y + 2, text)

def bottom_bar(bg_c=BLACK, tag="@troyvexrobotics", fg=CREAM):
    c.setFillColor(bg_c); c.rect(0, 0, SIZE, 68, fill=1, stroke=0)
    txt(tag, SIZE / 2, 22, "Courier-Bold", 22, fg, align="center")

# ═════════════════════════════════════════════════════════════════════════════
# SLIDES
# ═════════════════════════════════════════════════════════════════════════════

# ─── 1. COVER ────────────────────────────────────────────────────────────────
def slide_cover():
    bg(CREAM)
    c.drawImage(mk_photo(P_TEAM, tint_rgb=(245, 240, 232), tint_a=130, desat=0.5),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # Top header strip
    c.setFillColor(BLACK); c.rect(0, SIZE - 88, SIZE, 88, fill=1, stroke=0)
    txt("TROY VEX ROBOTICS  ·  FULLERTON, CA  ·  2025–26",
        SIZE / 2, SIZE - 58, "Courier-Bold", 20, WHITE, align="center")

    # Massive "VEX"
    txt("VEX", SIZE / 2, 618, "Helvetica-Bold", 340, BLACK, align="center")

    # Teal underline bar
    c.setFillColor(TEAL); c.rect(M, 604, SIZE - M * 2, 14, fill=1, stroke=0)

    txt("THE SPORT OF ROBOT BUILDING",
        SIZE / 2, 548, "Helvetica-Bold", 38, TEAL, align="center")
    rule(514, color=BLACK, w=1.5)
    txt("An explainer for everyone who's ever asked.",
        SIZE / 2, 466, "Courier", 28, BLACK, align="center")

    bottom_bar(BLACK, "@troyvexrobotics", CREAM)
    c.showPage()


# ─── 2. IT'S A SPORT ─────────────────────────────────────────────────────────
def slide_sport():
    c.drawImage(mk_halftone((0, 128, 128), (0, 80, 80), sp=28, r=4),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # Right photo panel
    split = 490
    c.drawImage(mk_photo(P_FIELD, w=SIZE - split, h=SIZE,
                          desat=0.8, tint_rgb=(0, 70, 70), tint_a=120),
                split, 0, SIZE - split, SIZE, preserveAspectRatio=False)
    c.setFillColor(WHITE); c.rect(split, 0, 3, SIZE, fill=1, stroke=0)

    # Big stacked text
    txt("IT'S",   80, 918, "Helvetica-Bold", 68,  WHITE)
    txt("A",      80, 798, "Helvetica-Bold", 150, WHITE)
    txt("SPORT.", 80, 608, "Helvetica-Bold", 146, WHITE)
    rule(585, x1=80, x2=split - 16, color=WHITE, w=2)

    txt("Teams build robots and", 80, 538, "Courier-Bold", 28, CREAM)
    txt("compete head-to-head.",  80, 502, "Courier-Bold", 28, CREAM)
    txt("Points. Rankings. Wins.",80, 466, "Courier-Bold", 28, CREAM)
    rule(440, x1=80, x2=split - 16, color=WHITE, w=1)

    stamp("NOT JUST A CLUB.", 80, 372, bg_c=WHITE, fg=TEAL, size=24, pad=14)

    bottom_bar(TEAL_D, "@troyvexrobotics", CREAM)
    c.showPage()


# ─── 3. IT'S ENGINEERING ─────────────────────────────────────────────────────
def slide_engineering():
    bg(CREAM_D)

    split = 530
    c.drawImage(mk_photo(P_ROBOT, w=SIZE - split, h=SIZE,
                          desat=0.8, tint_rgb=(0, 96, 96), tint_a=130),
                split, 0, SIZE - split, SIZE, preserveAspectRatio=False)
    c.setFillColor(TEAL);  c.rect(split, 0, 4, SIZE, fill=1, stroke=0)
    c.setFillColor(BLACK); c.rect(0, 0, 10, SIZE, fill=1, stroke=0)

    txt("IT'S",        24, 930, "Courier-Bold",   42, TEAL)
    txt("ENGINEERING.",24, 840, "Helvetica-Bold",  64, BLACK)
    rule(814, x1=24, x2=split - 20, color=BLACK, w=2.5)

    items = [
        ("01", "You design it."),
        ("02", "You build it."),
        ("03", "You program it."),
        ("04", "You fix it when it breaks."),
        ("05", "You win with it."),
    ]
    y = 760
    for num, item in items:
        txt(num,  24, y, "Courier-Bold", 18, TEAL)
        txt(item, 76, y, "Courier-Bold", 29, BLACK)
        y -= 108

    bottom_bar(BLACK, "@troyvexrobotics", CREAM)
    c.showPage()


# ─── 4. IT'S STRATEGY ────────────────────────────────────────────────────────
def slide_strategy():
    bg(BLACK)
    c.drawImage(mk_photo(P_FIELD, desat=0.88, tint_rgb=(0, 70, 70), tint_a=185),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    split = 560
    c.setFillColor(BLACK); c.setFillAlpha(0.82)
    c.rect(0, 0, split, SIZE, fill=1, stroke=0)
    c.setFillAlpha(1.0)

    c.setFillColor(TEAL); c.rect(0, 0, 10, SIZE, fill=1, stroke=0)

    txt("IT'S",      28, 908, "Courier-Bold",   46, SILVER)
    txt("STRATEGY.", 28, 806, "Helvetica-Bold",  94, WHITE)
    rule(782, x1=28, x2=split - 20, color=TEAL, w=3)

    body = ["The 12×12 field", "is a chess board.",
            "Every alliance matters.", "Every move is planned."]
    y = 726
    for line in body:
        txt(line, 28, y, "Courier-Bold", 29, CREAM)
        y -= 44

    rule(564, x1=28, x2=split - 20, color=TEAL, w=1)

    c.setFillColor(TEAL); c.roundRect(28, 440, split - 56, 108, 8, fill=1, stroke=0)
    txt("15 SEC AUTO  +  DRIVER SKILLS", 56, 514, "Helvetica-Bold", 25, WHITE)
    txt("+  TEAMWORK  =  THE FULL GAME", 56, 480, "Helvetica-Bold", 25, WHITE)

    bottom_bar(TEAL, "@troyvexrobotics", BLACK)
    c.showPage()


# ─── 5. IT'S A COMMUNITY ─────────────────────────────────────────────────────
def slide_community():
    bg(CREAM)
    c.drawImage(mk_photo(P_CROWD, tint_rgb=(245, 240, 232), tint_a=100, desat=0.5),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # Light overlay on upper area so black text reads
    c.setFillColor(WHITE); c.setFillAlpha(0.28)
    c.rect(0, 380, SIZE, SIZE - 380, fill=1, stroke=0)
    c.setFillAlpha(1.0)

    # Dark stats panel — bottom 38%
    c.setFillColor(BLACK); c.setFillAlpha(0.90)
    c.rect(0, 0, SIZE, 410, fill=1, stroke=0)
    c.setFillAlpha(1.0)
    c.setFillColor(TEAL); c.rect(0, 408, SIZE, 6, fill=1, stroke=0)

    # Upper headline over photo
    txt("IT'S A",      SIZE / 2, 790, "Courier-Bold",   52, BLACK, align="center")
    txt("COMMUNITY.",  SIZE / 2, 660, "Helvetica-Bold", 118, BLACK, align="center")
    rule(630, color=BLACK, w=2)

    # Stats in 3 columns
    col_w = SIZE // 3
    for i, (num, label) in enumerate([("60+", "CADETS"), ("7", "TEAMS"), ("1", "PROGRAM")]):
        cx = col_w * i + col_w // 2
        txt(num,   cx, 314, "Helvetica-Bold", 98,  TEAL,  align="center")
        txt(label, cx, 252, "Courier-Bold",   28,  CREAM, align="center")
        if i < 2:
            c.setFillColor(TEAL_D); c.rect(col_w * (i + 1) - 1, 130, 2, 210, fill=1, stroke=0)

    txt("From first build to nationals.",
        SIZE / 2, 118, "Courier-Bold", 26, SILVER, align="center")
    txt("@troyvexrobotics", SIZE / 2, 22, "Courier-Bold", 22, CREAM, align="center")
    c.showPage()


# ─── 6. IT'S CODE ────────────────────────────────────────────────────────────
def slide_code():
    bg(CREAM_D)

    # Teal header bar
    c.setFillColor(TEAL);  c.rect(0, SIZE - 80, SIZE, 80, fill=1, stroke=0)
    c.setFillColor(BLACK); c.rect(0, 0, 10, SIZE, fill=1, stroke=0)
    rule(SIZE - 80, color=BLACK, w=3)

    txt("IT'S CODE.", SIZE / 2, SIZE - 54, "Helvetica-Bold", 56, WHITE, align="center")

    # Typewriter / code block — full width available
    lines = [
        ("// ", "Autonomous mode. 15 seconds. No driver."),
        ("",    ""),
        ("if ", "(gamePhase == AUTONOMOUS) {"),
        ("    ", "robot.driveTo(scoringTarget);"),
        ("    ", "robot.score();"),
        ("}",   ""),
        ("",    ""),
        ("// ", "No driver. Just your algorithm."),
        ("// ", "Free points — if you wrote it right."),
    ]
    y = 840
    for kw, rest in lines:
        if not kw and not rest:
            y -= 32; continue
        kw_w = c.stringWidth(kw, "Courier-Bold", 30)
        txt(kw,   28,          y, "Courier-Bold", 30, TEAL)
        txt(rest, 28 + kw_w,   y, "Courier",      30, BLACK)
        y -= 50

    rule(232, color=BLACK, w=2)
    txt("And it worked at competition.", SIZE / 2, 178, "Courier-Bold", 28, TEAL, align="center")
    txt("Eventually.",                   SIZE / 2, 138, "Courier-Bold", 28, BLACK, align="center")

    bottom_bar(BLACK, "@troyvexrobotics", CREAM)
    c.showPage()


# ─── 7. IT'S COMPETITIVE ─────────────────────────────────────────────────────
def slide_competitive():
    c.drawImage(mk_halftone((0, 128, 128), (0, 80, 80), sp=24, r=3),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)
    c.drawImage(mk_photo(P_CHAMP, desat=0.88, tint_rgb=(0, 55, 55), tint_a=165),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # White top bar
    c.setFillColor(WHITE); c.rect(0, SIZE - 100, SIZE, 100, fill=1, stroke=0)
    rule(SIZE - 100, color=BLACK, w=3)
    txt("IT'S COMPETITIVE.", SIZE / 2, SIZE - 68, "Helvetica-Bold", 62, BLACK, align="center")

    txt("The best teams",      SIZE / 2, 734, "Helvetica-Bold", 70, WHITE, align="center")
    txt("don't just show up.", SIZE / 2, 640, "Helvetica-Bold", 70, WHITE, align="center")
    txt("They earn it.",       SIZE / 2, 526, "Helvetica-Bold", 82, CREAM, align="center")

    rule(492, color=WHITE, w=2)
    txt("REGIONALS  →  STATES  →  WORLDS",
        SIZE / 2, 434, "Courier-Bold", 34, SILVER, align="center")
    rule(400, color=WHITE, w=1)

    c.setFillColor(TEAL); c.roundRect(M, 296, SIZE - M * 2, 80, 8, fill=1, stroke=0)
    txt("Troy has been there.", SIZE / 2, 324, "Helvetica-Bold", 38, WHITE, align="center")

    bottom_bar(BLACK, "@troyvexrobotics", CREAM)
    c.showPage()


# ─── 8. CTA ──────────────────────────────────────────────────────────────────
def slide_cta():
    bg(CREAM)
    c.drawImage(mk_photo(P_TEAM, tint_rgb=(245, 240, 232), tint_a=138, desat=0.52),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # Thick border frame
    t = 24
    c.setFillColor(BLACK)
    c.rect(0, SIZE - t, SIZE, t, fill=1, stroke=0)
    c.rect(0, 0,        SIZE, t, fill=1, stroke=0)
    c.rect(0, 0,        t, SIZE, fill=1, stroke=0)
    c.rect(SIZE - t, 0, t, SIZE, fill=1, stroke=0)

    # Inner teal inset rule
    c.setStrokeColor(TEAL); c.setLineWidth(4)
    c.rect(42, 42, SIZE - 84, SIZE - 84, fill=0, stroke=1)

    # Main message
    txt("COME SEE",    SIZE / 2, 716, "Helvetica-Bold", 112, BLACK, align="center")
    txt("WHAT WE'RE",  SIZE / 2, 576, "Helvetica-Bold", 112, BLACK, align="center")
    txt("BUILDING.",   SIZE / 2, 436, "Helvetica-Bold", 112, TEAL,  align="center")

    rule(406, color=BLACK, w=2)
    txt("Troy VEX Robotics  ·  Fullerton, CA",
        SIZE / 2, 350, "Courier-Bold", 28, BLACK, align="center")
    rule(316, color=TEAL, w=3)
    txt("@troyvexrobotics", SIZE / 2, 258, "Courier-Bold", 38, TEAL, align="center")
    c.showPage()


# ═════════════════════════════════════════════════════════════════════════════
# GENERATE
# ═════════════════════════════════════════════════════════════════════════════
slide_cover()
slide_sport()
slide_engineering()
slide_strategy()
slide_community()
slide_code()
slide_competitive()
slide_cta()

c.save()

labels = ["cover", "sport", "engineering", "strategy",
          "community", "code", "competitive", "cta"]
doc = fitz.open(pdf_path)
images = []
for i, (page, lbl) in enumerate(zip(doc, labels)):
    mat = fitz.Matrix(1080 / page.rect.width, 1080 / page.rect.height)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    out_path = os.path.join(folder, f"slide_{i+1:02d}_{lbl}.png")
    pix.save(out_path)
    images.append(out_path)
doc.close()

for t in _tmp:
    try: os.unlink(t)
    except: pass

print(f"\nVintage carousel ready: {folder}")
print(f"   {len(images)} slides exported as individual PNGs")

# ── Write caption + hashtags ───────────────────────────────────────────────
caption = """So you've heard the word "VEX." But what actually is it?

It's a sport. It's engineering. It's strategy and code and competition — all in one.

Swipe through if you've ever wondered what we do here.

Troy VEX Robotics | Fullerton, CA | 2025–26"""

hashtags = """#VEXRobotics #TroyHighSchool #WhatIsVEX #Robotics #STEMsports
#TeamTroy #BuildSeason #RoboticsTok #EngineeringLife #HighSchoolRobotics
#LearnSTEM #TroyVEX #AutonomousMode #RobotBuilding #NextGenEngineers"""

with open(os.path.join(folder, "caption.txt"),   "w") as f: f.write(caption)
with open(os.path.join(folder, "hashtags.txt"),  "w") as f: f.write(hashtags)
print("   caption.txt + hashtags.txt written")


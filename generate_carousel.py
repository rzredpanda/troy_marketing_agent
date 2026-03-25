import os, datetime, tempfile
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageDraw, ImageFilter

# ── Register fonts ─────────────────────────────────────────────────────────────
FONTS = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Georgia",         FONTS + "georgia.ttf"))
pdfmetrics.registerFont(TTFont("Georgia-Bold",    FONTS + "georgiab.ttf"))
pdfmetrics.registerFont(TTFont("Georgia-Ital",    FONTS + "georgiai.ttf"))
pdfmetrics.registerFont(TTFont("Georgia-BoldItal",FONTS + "georgiaz.ttf"))

# ── Palette ────────────────────────────────────────────────────────────────────
BLACK  = HexColor("#0D0D0D")
RED    = HexColor("#C8102E")
GOLD   = HexColor("#D4A017")
WHITE  = HexColor("#FFFFFF")
CREAM  = HexColor("#EDE8DE")
GRAY   = HexColor("#1E1E1E")
DIM    = HexColor("#2A2A2A")

SIZE = 1080

# ── Photo assets ───────────────────────────────────────────────────────────────
ASSETS      = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "images")
PHOTO_COVER = os.path.join(ASSETS, "5X9A5831.JPG")   # full team on stage, nationals
PHOTO_SPORT = os.path.join(ASSETS, "5X9A4862.jpg")   # students watching robot at field
PHOTO_ROBOT = os.path.join(ASSETS, "5X9A5043.JPG")   # students focused at field
PHOTO_CROWD = os.path.join(ASSETS, "5X9A5626.JPG")   # cadets watching in stands
PHOTO_CHAMP = os.path.join(ASSETS, "TC.jpg")         # tournament champion

# ── Slug + output ──────────────────────────────────────────────────────────────
slug     = "explain-it-what-is-vex"
date_str = datetime.date.today().isoformat()
folder   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ready_to_post", f"{date_str}_{slug}")
os.makedirs(folder, exist_ok=True)
pdf_path = os.path.join(folder, "carousel.pdf")

c = canvas.Canvas(pdf_path, pagesize=(SIZE, SIZE))

# ── Photo prep ─────────────────────────────────────────────────────────────────
_tmp_photos = []

def photo_bg(img_path, alpha=130, gradient=False, crop_center=True):
    """Blend photo with dark overlay → temp JPEG. alpha 0=photo only, 255=black."""
    img = Image.open(img_path).convert("RGB")
    # Center-crop to square
    if crop_center:
        w, h = img.size
        side = min(w, h)
        left = (w - side) // 2
        top  = (h - side) // 2
        img  = img.crop((left, top, left + side, top + side))
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    rgba = img.convert("RGBA")
    if gradient:
        overlay = Image.new("RGBA", (SIZE, SIZE))
        draw = ImageDraw.Draw(overlay)
        for y in range(SIZE):
            t = y / SIZE  # 0=top(PIL), 1=bottom
            # Top 40%: heaviest overlay (title zone)
            # Bottom 30%: lighter (show photo)
            if t < 0.4:
                a = alpha
            elif t < 0.65:
                a = int(alpha * (1 - (t - 0.4) / 0.25 * 0.45))
            else:
                a = int(alpha * 0.55)
            draw.line([(0, y), (SIZE, y)], fill=(8, 8, 8, a))
    else:
        overlay = Image.new("RGBA", (SIZE, SIZE), (8, 8, 8, alpha))
    result = Image.alpha_composite(rgba, overlay).convert("RGB")
    tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
    result.save(tmp.name, "JPEG", quality=92)
    tmp.close()
    _tmp_photos.append(tmp.name)
    return tmp.name

def clip_photo(img_path, x, y, w, h, alpha=80, v_offset=0):
    """Draw a photo clipped to a rectangle (cover-fill mode). v_offset shifts crop."""
    img = Image.open(img_path).convert("RGB")
    iw, ih = img.size
    # Cover mode: scale so BOTH dimensions are >= target (no gaps)
    scale = max(w / iw, h / ih)
    new_w = int(iw * scale)
    new_h = int(ih * scale)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    # Center-crop with optional vertical offset
    left = (new_w - w) // 2
    top  = max(0, min((new_h - h) // 2 + v_offset, new_h - h))
    img  = img.crop((left, top, left + w, top + h))
    # Overlay
    rgba   = img.convert("RGBA")
    ovl    = Image.new("RGBA", (w, h), (8, 8, 8, alpha))
    result = Image.alpha_composite(rgba, ovl).convert("RGB")
    tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
    result.save(tmp.name, "JPEG", quality=92)
    tmp.close()
    _tmp_photos.append(tmp.name)
    c.drawImage(tmp.name, x, y, w, h)

# ── Drawing helpers ────────────────────────────────────────────────────────────
def txt(text, x, y, font, size, color, align="left"):
    c.setFillColor(color)
    c.setFont(font, size)
    if align == "center":
        c.drawCentredString(x, y, text)
    elif align == "right":
        c.drawRightString(x, y, text)
    else:
        c.drawString(x, y, text)

def wrap_txt(text, x, y, font, size, color, max_w, leading=None, align="left"):
    leading = leading or size * 1.4
    c.setFont(font, size)
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if c.stringWidth(test, font, size) <= max_w:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    c.setFillColor(color)
    for line in lines:
        if align == "center":
            c.drawCentredString(x, y, line)
        else:
            c.drawString(x, y, line)
        y -= leading
    return y

def pill(text, cx, y, bg=RED, fg=WHITE, font="Helvetica-Bold", size=20, px=24, py=10):
    c.setFont(font, size)
    tw = c.stringWidth(text, font, size)
    bw, bh = tw + px*2, size + py*2
    c.setFillColor(bg)
    c.roundRect(cx - bw/2, y - py, bw, bh, bh/2, fill=1, stroke=0)
    c.setFillColor(fg)
    c.drawCentredString(cx, y + py*0.3, text)

def hbar(y, x1=80, x2=None, color=WHITE, width=2):
    x2 = x2 or SIZE - 80
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1, y, x2, y)

def vbar(x, y1=0, y2=None, color=RED, width=10):
    y2 = y2 or SIZE
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x, y1, x, y2)

def bg(color):
    c.setFillColor(color)
    c.rect(0, 0, SIZE, SIZE, fill=1, stroke=0)

def tag(color=HexColor("#888888")):
    txt("@troyvexrobotics", SIZE/2, 42, "Helvetica", 22, color, align="center")


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — COVER
# Full-bleed team photo. Gradient overlay: dark at top for text, opens at bottom.
# Massive red VEX? stops the scroll.
# ══════════════════════════════════════════════════════════════════════════════
def slide_cover():
    c.drawImage(photo_bg(PHOTO_COVER, alpha=155, gradient=True),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # Top + bottom bars
    c.setFillColor(RED);  c.rect(0, SIZE-6, SIZE, 6,  fill=1, stroke=0)
    c.setFillColor(GOLD); c.rect(0, 0,      SIZE, 5,  fill=1, stroke=0)

    pill("EXPLAIN IT LIKE I'M 5", SIZE/2, 900, bg=RED, fg=WHITE, size=22)

    # Title
    txt("What is",  SIZE/2, 748, "Georgia-BoldItal", 96,  WHITE, align="center")
    txt("VEX?",     SIZE/2, 580, "Georgia-Bold",     230, RED,   align="center")

    # Gold underline
    c.setFillColor(GOLD); c.rect(180, 566, 720, 9, fill=1, stroke=0)

    txt("The sport of building robots, explained simply.",
        SIZE/2, 498, "Georgia-Ital", 36, CREAM, align="center")

    # Tag — no black highlight bar
    tag(HexColor("#BBBBBB"))

    c.showPage()


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — IT'S A SPORT
# Dark left panel (text), photo right panel. Bold split layout.
# ══════════════════════════════════════════════════════════════════════════════
def slide_sport():
    bg(BLACK)

    split = 570

    # Photo FIRST so text renders on top (magazine layered effect)
    clip_photo(PHOTO_SPORT, split, 0, SIZE - split, SIZE, alpha=30, v_offset=-40)

    # Diagonal slash — covers the split seam with dark bg triangle
    c.setFillColor(BLACK)
    p = c.beginPath()
    p.moveTo(split - 10, 0); p.lineTo(split + 55, 0)
    p.lineTo(split - 10, SIZE); p.close()
    c.drawPath(p, fill=1, stroke=0)

    # Red seam line
    c.setStrokeColor(RED); c.setLineWidth(3)
    c.line(split, 0, split, SIZE)

    # Text on top of everything
    # no slide number pill

    txt("IT'S A",  80, 848, "Georgia-BoldItal", 80,  WHITE)
    txt("SPORT.",  80, 706, "Georgia-Bold",     112, RED)

    c.setFillColor(GOLD); c.rect(80, 672, 430, 8, fill=1, stroke=0)

    wrap_txt("Teams design, build, and code a robot from scratch — then compete against other schools.",
             80, 620, "Georgia", 34, CREAM, max_w=split - 100, leading=46)

    hbar(298, x1=80, x2=split - 40, color=DIM, width=1.5)
    txt("Yes, there are playoffs.",  80, 265, "Helvetica-Bold", 30, RED)
    txt("Rankings. Eliminations.",   80, 225, "Georgia-Ital",   28, HexColor("#AAAAAA"))
    txt("A World Championship.",     80, 185, "Georgia-Ital",   28, HexColor("#AAAAAA"))

    txt("@troyvexrobotics", 80, 42, "Helvetica", 22, HexColor("#666666"))

    c.showPage()


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — THE FIELD
# Full red background. Massive white stat. Dark info pills.
# ══════════════════════════════════════════════════════════════════════════════
def slide_field():
    # Field photo background — gradient: dark at top (text), opens at bottom (field visible)
    c.drawImage(photo_bg(PHOTO_SPORT, alpha=155, gradient=True),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # Thin red top bar
    c.setFillColor(RED); c.rect(0, SIZE-6, SIZE, 6, fill=1, stroke=0)

    # no slide number pill

    txt("THE FIELD.",  SIZE/2, 950, "Georgia-BoldItal", 64, WHITE, align="center")
    hbar(910, x1=180, x2=SIZE-180, color=RED, width=3)

    # 12×12 well below the line — cap top lands ~80pt beneath hbar
    txt("12 × 12",    SIZE/2, 724, "Helvetica-Bold", 170, WHITE, align="center")
    txt("FOOT ARENA", SIZE/2, 654, "Helvetica-Bold",  50, GOLD,  align="center")

    hbar(616, x1=100, x2=SIZE-100, color=DIM, width=1.5)

    # Stat cards on semi-transparent dark bg
    cw, ch, gap = 286, 162, 22
    total = 3*cw + 2*gap
    sx = (SIZE - total) / 2

    stats = [("2", "alliances"), ("4", "robots"), ("2 min", "per match")]
    for i, (num, label) in enumerate(stats):
        cx = sx + i*(cw+gap)
        c.setFillAlpha(0.82)
        c.setFillColor(BLACK)
        c.roundRect(cx, 422, cw, ch, 14, fill=1, stroke=0)
        c.setFillAlpha(1.0)
        txt(num,   cx+cw/2, 548, "Helvetica-Bold", 62, WHITE, align="center")
        txt(label, cx+cw/2, 492, "Helvetica",      26, HexColor("#AAAAAA"), align="center")

    hbar(400, x1=80, x2=SIZE-80, color=DIM, width=1)
    txt("Verified: VRC Push Back (2025–26)",
        SIZE/2, 364, "Helvetica", 22, HexColor("#AAAAAA"), align="center")

    tag(HexColor("#888888"))
    c.showPage()


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — WHAT DOES THE ROBOT DO?
# Full photo background. Bottom-anchored bold text over gradient.
# ══════════════════════════════════════════════════════════════════════════════
def slide_robot():
    # Photo fills the slide
    c.drawImage(photo_bg(PHOTO_ROBOT, alpha=60, gradient=False),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # Heavy gradient on bottom half for text
    bottom_h = 560
    ovl = Image.new("RGBA", (SIZE, bottom_h))
    draw = ImageDraw.Draw(ovl)
    for y in range(bottom_h):
        t = y / bottom_h  # 0=bottom edge (darkest), 1=top of strip (lightest)
        a = int(220 * (1 - t))
        draw.line([(0, y), (SIZE, y)], fill=(8, 8, 8, a))
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    ovl.save(tmp.name, "PNG"); tmp.close(); _tmp_photos.append(tmp.name)
    c.drawImage(tmp.name, 0, 0, SIZE, bottom_h, mask='auto')

    # no slide number pill
    pill("NEW GAME EVERY YEAR", 200, 940, bg=RED, fg=WHITE, size=20)

    txt("THE CHALLENGE",  80, 560, "Georgia-Ital",    58, CREAM)
    txt("CHANGES.",       80, 470, "Georgia-Bold",   130, WHITE)
    txt("THE GRIND",      80, 358, "Georgia-Bold",    80, WHITE)
    txt("DOESN'T.",       80, 270, "Georgia-Bold",    80, RED)

    hbar(230, x1=80, x2=SIZE-80, color=DIM, width=1.5)
    wrap_txt("Stacking. Scoring. Climbing. Every season VEX drops a brand-new game.",
             80, 192, "Helvetica", 26, HexColor("#AAAAAA"), max_w=900, leading=38)

    tag()
    c.showPage()


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — WHO BUILDS IT?
# Dark bg. Massive text left. Photo panel right. Red vertical divider.
# ══════════════════════════════════════════════════════════════════════════════
def slide_who():
    bg(BLACK)

    split = 590

    # Photo FIRST — text renders on top
    clip_photo(PHOTO_CROWD, split, 0, SIZE-split, SIZE, alpha=20, v_offset=0)

    # Diagonal slash — dark triangle covers seam
    c.setFillColor(BLACK)
    p = c.beginPath()
    p.moveTo(split - 10, 0); p.lineTo(split + 50, 0)
    p.lineTo(split - 10, SIZE); p.close()
    c.drawPath(p, fill=1, stroke=0)
    c.setStrokeColor(RED); c.setLineWidth(4)
    c.line(split, 0, split, SIZE)

    # Text on top
    # no slide number pill

    txt("WHO",       80, 940, "Helvetica-Bold",    36, GOLD)
    txt("BUILDS",    80, 848, "Georgia-BoldItal", 118, WHITE)
    txt("IT?",       80, 728, "Georgia-Bold",     118, WHITE)

    hbar(700, x1=80, x2=split-30, color=RED, width=4)

    txt("STUDENTS.", 80, 632, "Georgia-Bold",     100, RED)
    txt("ONLY.",     80, 522, "Helvetica-Bold",   100, WHITE)

    hbar(496, x1=80, x2=split-30, color=DIM, width=1.5)

    facts = [
        ("Designs every part.",       "No engineer reviews it first."),
        ("Writes every line of code.", "No adult touches the keyboard."),
        ("Drives on comp day.",        "No coaches on the floor."),
    ]
    y = 452
    for bold, sub in facts:
        c.setFillColor(RED); c.circle(102, y+10, 7, fill=1, stroke=0)
        txt(bold, 122, y,    "Helvetica-Bold", 27, WHITE)
        txt(sub,  122, y-36, "Georgia-Ital",   25, HexColor("#888888"))
        y -= 92

    txt("@troyvexrobotics", 80, 42, "Helvetica", 22, HexColor("#666666"))

    c.showPage()


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — AUTONOMOUS MODE
# Full red. Gigantic "15" that nearly fills the slide.
# ══════════════════════════════════════════════════════════════════════════════
def slide_auton():
    bg(RED)

    # ── Header ────────────────────────────────────────────────────────────────
    txt("AUTONOMOUS MODE.", SIZE/2, 960, "Helvetica-Bold", 52, WHITE, align="center")
    hbar(918, x1=100, x2=SIZE-100, color=HexColor("#9B0B22"), width=2)

    # ── Hero number — pushed high, well clear of header line ─────────────────
    # baseline 730 → cap top ≈ 730 + 330*0.72 = 968 ... too high
    # baseline 650 → cap top ≈ 888 — tight. Use 280pt instead of 330pt.
    # With 280pt: cap top ≈ 650 + 280*0.72 = 852. 918-852 = 66pt gap. Good.
    txt("15", SIZE/2, 620, "Georgia-Bold", 290, WHITE, align="center")

    # ── Labels — clearly below the number ─────────────────────────────────────
    # baseline 620, no descender on "15" → visual bottom ≈ 620. Gap to SECONDS.
    hbar(580, x1=140, x2=SIZE-140, color=HexColor("#9B0B22"), width=1.5)

    txt("SECONDS",              SIZE/2, 510, "Helvetica-Bold", 68, BLACK,  align="center")
    hbar(472, x1=200, x2=SIZE-200, color=HexColor("#9B0B22"), width=1.5)

    txt("No driver. Just code.", SIZE/2, 416, "Georgia-BoldItal", 42, WHITE, align="center")
    txt("The robot runs itself for the first 15 seconds of every match.",
        SIZE/2, 362, "Helvetica",     26, HexColor("#FFCCCC"), align="center")

    # Bottom card
    c.setFillColor(BLACK)
    c.roundRect(80, 188, SIZE-160, 120, 14, fill=1, stroke=0)
    txt("If it works — free points.", SIZE/2, 240, "Helvetica-Bold", 38, WHITE, align="center")

    tag(HexColor("#FFAAAA"))
    c.showPage()


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — HOW DO YOU WIN?
# Dark bg. Three full-height color columns — Strategy / Driver / Design.
# ══════════════════════════════════════════════════════════════════════════════
def slide_win():
    # ── Photo texture background ──────────────────────────────────────────────
    c.drawImage(photo_bg(PHOTO_CHAMP, alpha=238, gradient=False),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # ── Full-height header strip ──────────────────────────────────────────────
    c.setFillColor(BLACK)
    c.rect(0, SIZE-110, SIZE, 110, fill=1, stroke=0)
    c.setFillColor(RED); c.rect(0, SIZE-6, SIZE, 6, fill=1, stroke=0)
    txt("HOW DO YOU WIN?", SIZE/2, SIZE-82, "Georgia-BoldItal", 62, WHITE, align="center")

    # ── Three equal bands — each 290pt tall, stacked, filling remaining space ──
    # Available: y=0 to y=970 (below header). 3 rows × 290pt + 2 dividers = 870+100 tag space
    bands = [
        ("01", "STRATEGY",
         "Know the game better than everyone else.",
         "Study the rulebook. The best teams find the edges.",
         970),
        ("02", "DRIVER SKILL",
         "Reps. Every day. No shortcuts.",
         "Matches are won in practice, not on competition day.",
         680),
        ("03", "ROBOT DESIGN",
         "Clean wiring. Zero slop. Tight chassis.",
         "Loose builds lose matches. That's not opinion — it's results.",
         390),
    ]

    for num, title, desc1, desc2, band_top in bands:
        band_h = 270
        by = band_top - band_h  # bottom of band

        # Semi-dark background panel
        c.setFillAlpha(0.65)
        c.setFillColor(BLACK)
        c.rect(0, by, SIZE, band_h, fill=1, stroke=0)
        c.setFillAlpha(1.0)

        # Red left accent bar
        c.setFillColor(RED)
        c.rect(0, by, 10, band_h, fill=1, stroke=0)

        # Gold number tag
        txt(num, 36, band_top - 42, "Helvetica-Bold", 22, GOLD)

        # Title
        txt(title, 36, band_top - 100, "Helvetica-Bold", 62, WHITE)

        # Divider
        hbar(band_top - 120, x1=36, x2=SIZE-36, color=HexColor("#333333"), width=1)

        # Description lines — generous leading, text well within bounds
        txt(desc1, 36, band_top - 164, "Georgia-Ital", 30, CREAM)
        txt(desc2, 36, band_top - 208, "Georgia-Ital", 28, HexColor("#888888"))

    # Bottom divider + tag
    hbar(100, x1=0, x2=SIZE, color=RED, width=3)
    tag(HexColor("#888888"))
    c.showPage()


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — FUN FACT / STAT
# Black bg. "12,000+" fills 80% of the slide in white. Gold sub-line.
# ══════════════════════════════════════════════════════════════════════════════
def slide_stat():
    bg(BLACK)
    pill("FUN FACT", SIZE/2, 1016, bg=RED, fg=WHITE, size=22)  # keep — content label, not nav widget
    hbar(976, x1=80, x2=SIZE-80, color=DIM, width=1.5)

    txt("12,000+", SIZE/2, 680, "Georgia-Bold", 220, WHITE, align="center")

    hbar(646, x1=80, x2=SIZE-80, color=RED, width=4)

    txt("TEAMS WORLDWIDE",      SIZE/2, 594, "Helvetica-Bold", 52, GOLD,  align="center")
    txt("competing across",     SIZE/2, 534, "Helvetica",      36, CREAM, align="center")
    txt("50+ COUNTRIES",        SIZE/2, 482, "Helvetica-Bold", 52, WHITE, align="center")

    hbar(450, x1=200, x2=SIZE-200, color=DIM, width=1.5)

    txt("One World Championship.",
        SIZE/2, 398, "Georgia-BoldItal", 46, RED, align="center")

    # Verify note
    c.setFillColor(DIM)
    c.roundRect(100, 240, SIZE-200, 100, 12, fill=1, stroke=0)
    txt("Verify before posting — check roboticseducation.org",
        SIZE/2, 284, "Helvetica", 22, HexColor("#888888"), align="center")

    tag()
    c.showPage()


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — CTA
# Tournament Champion photo. Lighter overlay so team reads clearly.
# ══════════════════════════════════════════════════════════════════════════════
def slide_cta():
    c.drawImage(photo_bg(PHOTO_CHAMP, alpha=120, gradient=False),
                0, 0, SIZE, SIZE, preserveAspectRatio=False)

    # Top gold + bottom red bars
    c.setFillColor(GOLD); c.rect(0, SIZE-8, SIZE, 8, fill=1, stroke=0)
    c.setFillColor(RED);  c.rect(0, 0,      SIZE, 6, fill=1, stroke=0)

    txt("SAVE THIS.",          SIZE/2, 826, "Georgia-Bold",    110, WHITE, align="center")
    txt("Send it to your parents.",
                               SIZE/2, 722, "Georgia-Ital",     50, CREAM, align="center")

    hbar(682, x1=180, x2=SIZE-180, color=RED, width=4)

    txt("Seven teams. 60+ cadets.",
        SIZE/2, 628, "Georgia-BoldItal", 44, CREAM, align="center")
    txt("Come see what we're building.",
        SIZE/2, 570, "Georgia-Ital",     38, HexColor("#BBBBBB"), align="center")

    # CTA card
    c.setFillColor(RED)
    c.roundRect(80, 388, SIZE-160, 148, 20, fill=1, stroke=0)
    txt("Follow  @troyvexrobotics",
        SIZE/2, 474, "Helvetica-Bold", 40, WHITE, align="center")
    txt("for more robotics content",
        SIZE/2, 420, "Helvetica",      28, HexColor("#FFCCCC"), align="center")

    # Tag — no black highlight bar
    tag(HexColor("#CCCCCC"))

    c.showPage()


# ── Render ────────────────────────────────────────────────────────────────────
slide_cover()
slide_sport()
slide_field()
slide_robot()
slide_who()
slide_auton()
slide_win()
slide_stat()
slide_cta()

c.save()
for _p in _tmp_photos:
    try: os.unlink(_p)
    except: pass

import sys; print(f"PDF saved: {pdf_path}", file=sys.stderr)

# ── PNG export ────────────────────────────────────────────────────────────────
import fitz
doc = fitz.open(pdf_path)
labels = ["cover"] + [f"{i+1:02d}" for i in range(1, len(doc)-1)] + ["cta"]
for i, page in enumerate(doc):
    pix = page.get_pixmap(matrix=fitz.Matrix(150/72, 150/72))
    out = os.path.join(folder, f"slide_{i+1:02d}_{labels[i]}.png")
    pix.save(out)
    print(f"  {os.path.basename(out)}", file=sys.stderr)
doc.close()
print(f"\nDone: {len(labels)} slides -> {folder}", file=sys.stderr)

# ── Caption & hashtags ────────────────────────────────────────────────────────
hook = "Nobody explained this to you. We will."
body = (
    "VEX Robotics is a full-on sport -- teams design, build, and code a robot from scratch.\n"
    "Then compete against other schools in timed matches on a 12x12 ft field.\n"
    "Swipe through -- every slide breaks it down, no prior knowledge needed."
)
cta  = "Save this. Send it to your parents. They'll finally get it."
caption = f"{hook}\n\n{body}\n\n{cta}"

CORE        = "#TroyVEX #TroyRobotics #VEXRobotics #VRC #BuildSeason"
SERIES_TAGS = "#LearnRobotics #STEMEducation #RoboticsForBeginners #TechExplained"
REACH       = "#HighSchoolRobotics #STEMKids #FutureEngineer #RoboticsClub"
hashtags    = f"{CORE} {SERIES_TAGS} {REACH}"

with open(os.path.join(folder, "caption.txt"),  "w", encoding="utf-8") as f: f.write(caption  + "\n")
with open(os.path.join(folder, "hashtags.txt"), "w", encoding="utf-8") as f: f.write(hashtags + "\n")
print(f"\nCaption + hashtags written.", file=sys.stderr)

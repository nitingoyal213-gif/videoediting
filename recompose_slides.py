from PIL import Image, ImageDraw, ImageFont
import os, math, textwrap

W, H = 1080, 1440
OUT = "/home/user/videoediting/slides"
os.makedirs(OUT, exist_ok=True)

# Colors
DARK_GREEN = "#1C2B1C"
CREAM = "#F0EBE0"
LIME = "#C5F135"
WHITE = "#FFFFFF"
BLACK = "#1A1A1A"
DARK = "#1C2B1C"

def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

# Font paths
FONT_REG  = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def draw_text_wrapped(draw, text, x, y, max_w, fnt, fill, line_spacing=0.98, align="left"):
    """Draw word-wrapped text and return final y."""
    words = text.split()
    lines = []
    line = ""
    for w in words:
        test = (line + " " + w).strip()
        bbox = draw.textbbox((0, 0), test, font=fnt)
        if bbox[2] - bbox[0] <= max_w:
            line = test
        else:
            if line:
                lines.append(line)
            line = w
    if line:
        lines.append(line)

    sample_h = draw.textbbox((0, 0), "Ag", font=fnt)[3]
    line_h = int(sample_h * line_spacing)
    cur_y = y
    for ln in lines:
        if align == "center":
            bw = draw.textbbox((0, 0), ln, font=fnt)[2]
            draw.text((x + (max_w - bw) // 2, cur_y), ln, font=fnt, fill=fill)
        else:
            draw.text((x, cur_y), ln, font=fnt, fill=fill)
        cur_y += line_h
    return cur_y

def draw_slide_number(draw, num, total, bg_is_dark):
    color = WHITE if bg_is_dark else DARK
    fnt = font(FONT_REG, 28)
    draw.text((60, 60), f"{num:02d}/{total:02d}", font=fnt, fill=color)

def oval_around_word(draw, word, x, y, fnt, color, pad_x=18, pad_y=10, width=4):
    """Draw a hand-drawn style oval around a word at position (x,y)."""
    bbox = draw.textbbox((x, y), word, font=fnt)
    ex = bbox[0] - pad_x
    ey = bbox[1] - pad_y
    ew = bbox[2] - bbox[0] + pad_x * 2
    eh = bbox[3] - bbox[1] + pad_y * 2
    # Draw rough oval with multiple arcs for hand-drawn feel
    for offset in range(-2, 3, 2):
        draw.ellipse([ex + offset, ey + offset, ex + ew - offset, ey + eh - offset],
                     outline=color, width=width)

def draw_highlight_box(draw, x, y, text, fnt, fill_color, text_color=BLACK):
    bbox = draw.textbbox((x, y), text, font=fnt)
    pad = 8
    draw.rectangle([bbox[0]-pad, bbox[1]-6, bbox[2]+pad, bbox[3]+6], fill=fill_color)
    draw.text((x, y), text, font=fnt, fill=text_color)
    return bbox

# ─── SLIDE 1 ───────────────────────────────────────────────────────────────────
def slide1():
    img = Image.new("RGB", (W, H), hex_to_rgb(DARK_GREEN))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 1, 9, True)

    f_big = font(FONT_BOLD, 110)
    f_body = font(FONT_REG, 38)

    # headline line 1
    draw.text((60, 180), "The internet", font=f_big, fill=WHITE)
    draw.text((60, 310), "has a", font=f_big, fill=WHITE)
    # "problem." with oval
    prob_y = 440
    draw.text((60, prob_y), "problem.", font=f_big, fill=WHITE)
    # oval
    bbox = draw.textbbox((60, prob_y), "problem.", font=f_big)
    draw.ellipse([bbox[0]-20, bbox[1]-18, bbox[2]+20, bbox[3]+18], outline=LIME, width=5)
    # hand-drawn line under oval
    draw.line([(bbox[0]-20, bbox[3]+30), (bbox[2]+20, bbox[3]+30)], fill=LIME, width=3)
    draw.line([(bbox[0], bbox[3]+38), (bbox[2], bbox[3]+38)], fill=LIME, width=2)

    # divider line
    draw.line([(60, 620), (W-60, 620)], fill=WHITE, width=1)

    # body text
    draw_text_wrapped(draw, "We've been thinking about this\na lot lately.", 60, 660, W-120, f_body, WHITE, line_spacing=1.4)

    img.save(f"{OUT}/slide_01.png")
    print("Slide 1 done")

# ─── SLIDE 2 ───────────────────────────────────────────────────────────────────
def slide2():
    img = Image.new("RGB", (W, H), hex_to_rgb(CREAM))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 2, 9, False)

    f_head = font(FONT_REG, 72)
    f_bold = font(FONT_BOLD, 72)

    draw.text((60, 160), "Every answer", font=f_head, fill=DARK)
    draw.text((60, 250), "creates", font=f_head, fill=DARK)

    # green highlighted "10 more tabs."
    tab_y = 340
    bbox = draw.textbbox((60, tab_y), "10 more tabs.", font=f_bold)
    draw.rectangle([bbox[0]-8, bbox[1]-6, bbox[2]+8, bbox[3]+6], fill=LIME)
    draw.text((60, tab_y), "10 more tabs.", font=f_bold, fill=DARK)

    # browser window
    bw_x, bw_y, bw_w, bw_h = 60, 500, W-120, 760
    draw.rectangle([bw_x, bw_y, bw_x+bw_w, bw_y+bw_h], fill=hex_to_rgb("#1C2B1C"), outline=hex_to_rgb("#333333"), width=2)

    # browser title bar
    draw.rectangle([bw_x, bw_y, bw_x+bw_w, bw_y+50], fill=hex_to_rgb("#2A3D2A"))
    for i, (cx, cy, cr) in enumerate([(bw_x+20, bw_y+25, 8), (bw_x+44, bw_y+25, 8), (bw_x+68, bw_y+25, 8)]):
        colors = ["#FF5F57", "#FFBD2E", "#28C941"]
        draw.ellipse([cx-cr, cy-cr, cx+cr, cy+cr], fill=colors[i])

    tabs = [
        "best protein intake on glp-1",
        "muscle loss on glp-1",
        "how much protein per day",
        "protein timing",
        "whey or plant protein",
        "...and 4 more",
    ]
    f_tab = font(FONT_REG, 30)
    f_x_btn = font(FONT_REG, 22)
    tab_start = bw_y + 70
    for i, tab in enumerate(tabs):
        row_y = tab_start + i * 108
        row_bg = hex_to_rgb("#243524") if i % 2 == 0 else hex_to_rgb("#1C2B1C")
        draw.rectangle([bw_x+2, row_y, bw_x+bw_w-2, row_y+95], fill=row_bg)
        draw.text((bw_x+20, row_y+28), tab, font=f_tab, fill=WHITE)
        draw.text((bw_x+bw_w-40, row_y+28), "×", font=f_x_btn, fill=hex_to_rgb("#888888"))

    img.save(f"{OUT}/slide_02.png")
    print("Slide 2 done")

# ─── SLIDE 3 ───────────────────────────────────────────────────────────────────
def slide3():
    img = Image.new("RGB", (W, H), hex_to_rgb(CREAM))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 3, 9, False)

    f_head = font(FONT_REG, 72)
    f_bold = font(FONT_BOLD, 72)
    f_bubble = font(FONT_BOLD, 28)

    draw.text((60, 160), "Every search", font=f_head, fill=DARK)
    draw.text((60, 250), "creates", font=f_head, fill=DARK)

    # green highlight
    hl_y = 340
    bbox = draw.textbbox((60, hl_y), "20 more opinions.", font=f_bold)
    draw.rectangle([bbox[0]-8, bbox[1]-6, bbox[2]+8, bbox[3]+6], fill=LIME)
    draw.text((60, hl_y), "20 more opinions.", font=f_bold, fill=DARK)

    # speech bubbles
    bubbles = [
        ("THIS WORKED\nFOR ME", 60, 490),
        ("NOT TRUE", 550, 490),
        ("TRY THIS", 300, 630),
        ("DO THIS\nINSTEAD", 620, 620),
        ("IT DEPENDS", 60, 770),
        ("NOPE", 500, 780),
        ("THIS IS KEY", 60, 910),
        ("ACTUALLY...", 480, 910),
    ]

    for text, bx, by in bubbles:
        lines = text.split("\n")
        max_w = max(draw.textbbox((0,0), l, font=f_bubble)[2] for l in lines)
        max_h = sum(draw.textbbox((0,0), l, font=f_bubble)[3] for l in lines)
        pad = 18
        box = [bx, by, bx + max_w + pad*2, by + max_h + pad*2 + (len(lines)-1)*8]
        draw.rounded_rectangle(box, radius=12, fill=WHITE, outline=DARK, width=2)
        ty = by + pad
        for ln in lines:
            draw.text((bx + pad, ty), ln, font=f_bubble, fill=DARK)
            ty += draw.textbbox((0,0), ln, font=f_bubble)[3] + 4

    # "...AND MORE"
    f_more = font(FONT_REG, 30)
    draw.text((60, 1080), "...AND MORE", font=f_more, fill=hex_to_rgb("#666666"))

    img.save(f"{OUT}/slide_03.png")
    print("Slide 3 done")

# ─── SLIDE 4 ───────────────────────────────────────────────────────────────────
def slide4():
    img = Image.new("RGB", (W, H), hex_to_rgb(CREAM))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 4, 9, False)

    f_head = font(FONT_REG, 72)
    f_bold = font(FONT_BOLD, 72)
    f_list = font(FONT_REG, 30)

    draw.text((60, 160), "Every opinion", font=f_head, fill=DARK)
    draw.text((60, 250), "creates", font=f_head, fill=DARK)

    # yellow highlight
    hl_y = 340
    bbox = draw.textbbox((60, hl_y), "30 more questions.", font=f_bold)
    draw.rectangle([bbox[0]-8, bbox[1]-6, bbox[2]+8, bbox[3]+6], fill="#FFD700")
    draw.text((60, hl_y), "30 more questions.", font=f_bold, fill=DARK)

    questions = [
        "What about muscle?",
        "Will I lose strength?",
        "How much protein?",
        "What should I eat?",
        "Cardio or weights?",
        "What about fibre?",
        "Supplements?",
        "Maintenance calories?",
        "Will I regain?",
        "How do I know?",
        "Am I doing this right?",
    ]
    q_x, q_y = 80, 480
    lh = 72
    for q in questions:
        draw.text((q_x, q_y), q, font=f_list, fill=DARK)
        q_y += lh

    # bracket
    brace_x = 800
    brace_top = 480
    brace_bot = q_y - lh // 2
    brace_mid = (brace_top + brace_bot) // 2
    lw = 4
    draw.line([(brace_x+20, brace_top), (brace_x, brace_top)], fill=DARK, width=lw)
    draw.line([(brace_x, brace_top), (brace_x, brace_mid-30)], fill=DARK, width=lw)
    draw.line([(brace_x, brace_mid-30), (brace_x-20, brace_mid)], fill=DARK, width=lw)
    draw.line([(brace_x-20, brace_mid), (brace_x, brace_mid+30)], fill=DARK, width=lw)
    draw.line([(brace_x, brace_mid+30), (brace_x, brace_bot)], fill=DARK, width=lw)
    draw.line([(brace_x, brace_bot), (brace_x+20, brace_bot)], fill=DARK, width=lw)

    # question mark
    f_qmark = font(FONT_BOLD, 80)
    draw.text((brace_x + 30, brace_mid - 50), "?", font=f_qmark, fill=DARK)

    img.save(f"{OUT}/slide_04.png")
    print("Slide 4 done")

# ─── SLIDE 5 ───────────────────────────────────────────────────────────────────
def slide5():
    img = Image.new("RGB", (W, H), hex_to_rgb(DARK_GREEN))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 5, 9, True)

    f_big = font(FONT_BOLD, 80)

    # Sketchy oval in center
    ow, oh = 820, 600
    ox = (W - ow) // 2
    oy = (H - oh) // 2
    # Multiple strokes for sketchy feel
    for d in range(0, 12, 4):
        draw.ellipse([ox-d, oy-d, ox+ow+d, oy+oh+d], outline=LIME, width=3)

    # centered text inside
    lines = ["Especially", "when it comes", "to your health."]
    f_line = font(FONT_BOLD, 72)
    lh = 95
    ty = oy + (oh - len(lines)*lh) // 2
    for ln in lines:
        tw = draw.textbbox((0,0), ln, font=f_line)[2]
        draw.text(((W - tw) // 2, ty), ln, font=f_line, fill=WHITE)
        ty += lh

    img.save(f"{OUT}/slide_05.png")
    print("Slide 5 done")

# ─── SLIDE 6 ───────────────────────────────────────────────────────────────────
def slide6():
    img = Image.new("RGB", (W, H), hex_to_rgb(CREAM))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 6, 9, False)

    f_big = font(FONT_BOLD, 80)

    lines = ["Especially", "when it comes", "to GLP-1."]
    lh = 100
    total_h = len(lines) * lh
    ty_start = (H - total_h) // 2 - 80

    # oval around text block
    max_tw = max(draw.textbbox((0,0), ln, font=f_big)[2] for ln in lines)
    ow, oh = max_tw + 80, total_h + 60
    ox = (W - ow) // 2
    oy = ty_start - 40
    for d in range(0, 10, 4):
        draw.ellipse([ox-d, oy-d, ox+ow+d, oy+oh+d], outline=DARK, width=3)

    ty = ty_start
    for ln in lines:
        tw = draw.textbbox((0,0), ln, font=f_big)[2]
        draw.text(((W - tw) // 2, ty), ln, font=f_big, fill=DARK)
        ty += lh

    # scribble underlines
    bottom = oy + oh + 40
    for i in range(3):
        ux = (W - 400) // 2 + i * 30
        draw.line([(ux, bottom + i*14), (ux + 400 - i*30, bottom + i*14 + 6)], fill=LIME, width=5)

    img.save(f"{OUT}/slide_06.png")
    print("Slide 6 done")

# ─── SLIDE 7 ───────────────────────────────────────────────────────────────────
def slide7():
    img = Image.new("RGB", (W, H), hex_to_rgb(DARK_GREEN))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 7, 9, True)

    f_big = font(FONT_BOLD, 100)
    f_body = font(FONT_REG, 36)

    draw.text((60, 200), "The problem", font=f_big, fill=WHITE)
    draw.text((60, 320), "isn't", font=f_big, fill=WHITE)

    # "information" with oval
    info_y = 440
    draw.text((60, info_y), "information", font=f_big, fill=WHITE)
    bbox = draw.textbbox((60, info_y), "information", font=f_big)
    draw.ellipse([bbox[0]-18, bbox[1]-14, bbox[2]+18, bbox[3]+14], outline=WHITE, width=4)

    draw.text((60, 570), "anymore.", font=f_big, fill=WHITE)

    # divider
    draw.line([(60, 720), (W-60, 720)], fill=hex_to_rgb("#FFFFFF44"), width=1)

    # circled "i" icon
    draw.ellipse([60, 760, 100, 800], outline=WHITE, width=2)
    f_i = font(FONT_BOLD, 26)
    draw.text((75, 762), "i", font=f_i, fill=WHITE)

    draw_text_wrapped(draw, "We have more of it than we can consume.", 120, 762, W-180, f_body, WHITE, line_spacing=1.4)

    img.save(f"{OUT}/slide_07.png")
    print("Slide 7 done")

# ─── SLIDE 8 ───────────────────────────────────────────────────────────────────
def slide8():
    img = Image.new("RGB", (W, H), hex_to_rgb(CREAM))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 8, 9, False)

    f_head = font(FONT_REG, 72)
    f_bold = font(FONT_BOLD, 72)
    f_body = font(FONT_REG, 36)

    draw.text((60, 160), "The problem is", font=f_head, fill=DARK)
    draw.text((60, 250), "figuring out what", font=f_head, fill=DARK)

    # green highlight "actually matters."
    hl_y = 340
    bbox = draw.textbbox((60, hl_y), "actually matters.", font=f_bold)
    draw.rectangle([bbox[0]-8, bbox[1]-6, bbox[2]+8, bbox[3]+6], fill=LIME)
    draw.text((60, hl_y), "actually matters.", font=f_bold, fill=DARK)

    # crosshair / target
    cx, cy, r = W//2, 650, 100
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=DARK, width=4)
    draw.ellipse([cx-r//2, cy-r//2, cx+r//2, cy+r//2], outline=DARK, width=4)
    draw.ellipse([cx-10, cy-10, cx+10, cy+10], fill=DARK)
    draw.line([(cx-r-30, cy), (cx+r+30, cy)], fill=DARK, width=3)
    draw.line([(cx, cy-r-30), (cx, cy+r+30)], fill=DARK, width=3)

    # divider
    draw.line([(60, 800), (W-60, 800)], fill=hex_to_rgb("#00000030"), width=1)

    draw_text_wrapped(draw, "We don't need more. We need clarity.", 60, 840, W-120, f_body, DARK, line_spacing=1.4)

    img.save(f"{OUT}/slide_08.png")
    print("Slide 8 done")

# ─── SLIDE 9 ───────────────────────────────────────────────────────────────────
def slide9():
    img = Image.new("RGB", (W, H), hex_to_rgb(DARK_GREEN))
    draw = ImageDraw.Draw(img)
    draw_slide_number(draw, 9, 9, True)

    f_big = font(FONT_BOLD, 95)
    f_recompose = font(FONT_BOLD, 110)
    f_sub = font(FONT_REG, 30)

    draw.text((60, 200), "We've become", font=f_big, fill=WHITE)

    # "obsessed" with oval
    obs_y = 320
    draw.text((60, obs_y), "obsessed", font=f_big, fill=WHITE)
    bbox = draw.textbbox((60, obs_y), "obsessed", font=f_big)
    draw.ellipse([bbox[0]-18, bbox[1]-14, bbox[2]+18, bbox[3]+14], outline=WHITE, width=4)

    draw.text((60, 440), "with solving", font=f_big, fill=WHITE)
    draw.text((60, 555), "that.", font=f_big, fill=WHITE)

    # scribble underline under "that."
    that_bbox = draw.textbbox((60, 555), "that.", font=f_big)
    draw.line([(60, that_bbox[3]+12), (that_bbox[2], that_bbox[3]+12)], fill=LIME, width=4)
    draw.line([(60, that_bbox[3]+22), (that_bbox[2]-40, that_bbox[3]+22)], fill=LIME, width=3)

    # Lime bottom strip
    strip_y = H - 360
    draw.rectangle([(0, strip_y), (W, H)], fill=hex_to_rgb(LIME))

    # torn paper edge
    import random
    random.seed(42)
    points = [(0, strip_y)]
    for x in range(0, W+40, 40):
        jitter = random.randint(-18, 18)
        points.append((x, strip_y + jitter))
    points.append((W, strip_y))
    points.append((W, strip_y - 10))
    points.append((0, strip_y - 10))
    draw.polygon(points, fill=hex_to_rgb(LIME))

    # "Recompose" text
    tw = draw.textbbox((0,0), "Recompose", font=f_recompose)[2]
    draw.text(((W - tw) // 2, strip_y + 40), "Recompose", font=f_recompose, fill=BLACK)

    # tagline
    tagline = "RETHINK. REBUILD. RECOMPOSE."
    tw2 = draw.textbbox((0,0), tagline, font=f_sub)[2]
    draw.text(((W - tw2) // 2, strip_y + 175), tagline, font=f_sub, fill=BLACK)

    img.save(f"{OUT}/slide_09.png")
    print("Slide 9 done")

slide1()
slide2()
slide3()
slide4()
slide5()
slide6()
slide7()
slide8()
slide9()
print("All 9 slides generated!")

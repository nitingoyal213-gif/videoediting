from PIL import Image, ImageDraw, ImageFont
import os, random, math

W, H = 1080, 1440
OUT = "/home/user/videoediting/slides_v2"
os.makedirs(OUT, exist_ok=True)

# ── Colors ──────────────────────────────────────────────────────────────────
GREEN   = (28, 43, 28)       # dark forest green
CREAM   = (240, 235, 224)    # warm off-white
LIME    = (197, 241, 53)     # bright yellow-green
WHITE   = (255, 255, 255)
BLACK   = (20, 20, 20)
DARK    = (28, 43, 28)

# ── Fonts ───────────────────────────────────────────────────────────────────
OSWALD   = "/home/user/videoediting/fonts/Oswald.ttf"
INTER    = "/home/user/videoediting/fonts/Inter.ttf"
LIB_REG  = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
LIB_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def fnt(path, size, variation_weight=None):
    f = ImageFont.truetype(path, size)
    if variation_weight and path == OSWALD:
        try:
            f.set_variation_by_axes([variation_weight])
        except Exception:
            pass
    return f

# Preload common fonts
def oswald(size, weight=700):
    f = ImageFont.truetype(OSWALD, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f

def inter(size):
    return ImageFont.truetype(INTER, size)

def inter_bold(size):
    f = ImageFont.truetype(INTER, size)
    try:
        f.set_variation_by_axes([700])
    except Exception:
        pass
    return f

# ── Helpers ─────────────────────────────────────────────────────────────────
def text_w(draw, text, fnt):
    return draw.textbbox((0,0), text, font=fnt)[2]

def text_h(draw, text, fnt):
    bb = draw.textbbox((0,0), text, font=fnt)
    return bb[3] - bb[1]

def draw_slide_num(draw, n, dark_bg=True):
    color = (180, 180, 180) if dark_bg else (120, 120, 120)
    f = inter(26)
    draw.text((52, 48), f"{n:02d}/09", font=f, fill=color)

def wrap_lines(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if text_w(draw, test, fnt) <= max_w:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def draw_wrapped(draw, text, x, y, max_w, fnt, color, lh_mult=1.15, align="left"):
    lines = wrap_lines(draw, text, fnt, max_w)
    h = text_h(draw, "Ag", fnt)
    lh = int(h * lh_mult)
    for ln in lines:
        if align == "center":
            lw = text_w(draw, ln, fnt)
            draw.text((x + (max_w - lw)//2, y), ln, font=fnt, fill=color)
        else:
            draw.text((x, y), ln, font=fnt, fill=color)
        y += lh
    return y

def sketchy_oval(draw, x, y, w, h, color, lw=4, seed=0):
    """Draw a rough hand-drawn looking oval."""
    random.seed(seed)
    cx, cy = x + w//2, y + h//2
    rx, ry = w//2, h//2
    pts = []
    steps = 120
    for i in range(steps + 4):
        angle = 2 * math.pi * i / steps
        jx = random.randint(-4, 4)
        jy = random.randint(-3, 3)
        px = cx + int((rx + jx) * math.cos(angle))
        py = cy + int((ry + jy) * math.sin(angle))
        pts.append((px, py))
    for i in range(1, len(pts)):
        draw.line([pts[i-1], pts[i]], fill=color, width=lw)

def highlight_box(draw, x, y, text, fnt, fill, text_color=BLACK, pad_x=12, pad_y=8):
    bb = draw.textbbox((x, y), text, font=fnt)
    draw.rectangle([bb[0]-pad_x, bb[1]-pad_y, bb[2]+pad_x, bb[3]+pad_y], fill=fill)
    draw.text((x, y), text, font=fnt, fill=text_color)
    return bb

def underline_text(draw, x, y, text, fnt, line_color, thickness=5):
    bb = draw.textbbox((x, y), text, font=fnt)
    uy = bb[3] + 6
    draw.line([(bb[0], uy), (bb[2], uy)], fill=line_color, width=thickness)
    draw.line([(bb[0]+4, uy+10), (bb[2]-10, uy+10)], fill=line_color, width=3)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 1 — "The internet has a problem."
# ═══════════════════════════════════════════════════════════════════════════
def slide1():
    img = Image.new("RGB", (W, H), GREEN)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 1, dark_bg=True)

    f_head = oswald(148)
    f_body = inter(36)

    y = 160
    draw.text((52, y), "The internet", font=f_head, fill=WHITE)
    y += 162
    draw.text((52, y), "has a", font=f_head, fill=WHITE)
    y += 162

    # "problem." with sketchy oval
    prob_text = "problem."
    draw.text((52, y), prob_text, font=f_head, fill=WHITE)
    bb = draw.textbbox((52, y), prob_text, font=f_head)
    pw, ph = bb[2]-bb[0], bb[3]-bb[1]
    sketchy_oval(draw, bb[0]-28, bb[1]-20, pw+56, ph+40, LIME, lw=5, seed=1)

    # double underline (lime)
    uy = bb[3] + 28
    draw.line([(52, uy), (52+pw+10, uy)], fill=LIME, width=5)
    draw.line([(52+20, uy+14), (52+pw-10, uy+14)], fill=LIME, width=3)

    # divider
    y_div = 740
    draw.line([(52, y_div), (W-52, y_div)], fill=(255,255,255,60), width=1)

    # body
    f_body = inter(38)
    draw.text((52, y_div + 50), "We've been thinking about this", font=f_body, fill=(200,210,200))
    draw.text((52, y_div + 100), "a lot lately.", font=f_body, fill=(200,210,200))

    img.save(f"{OUT}/slide_01.png")
    print("✓ Slide 1")

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 2 — "Every answer creates 10 more tabs."
# ═══════════════════════════════════════════════════════════════════════════
def slide2():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 2, dark_bg=False)

    f_head = oswald(100)
    f_hl   = oswald(100)
    f_tab  = inter(30)
    f_small= inter(24)

    draw.text((52, 140), "Every answer", font=f_head, fill=DARK)
    draw.text((52, 250), "creates", font=f_head, fill=DARK)

    # lime highlighted "10 more tabs."
    hl_y = 368
    hl_text = "10 more tabs."
    bb = draw.textbbox((52, hl_y), hl_text, font=f_hl)
    draw.rectangle([bb[0]-10, bb[1]-8, bb[2]+10, bb[3]+8], fill=LIME)
    draw.text((52, hl_y), hl_text, font=f_hl, fill=DARK)

    # arrow
    draw.text((bb[2]+20, hl_y+20), "↗", font=inter(48), fill=DARK)

    # Browser window
    bx, by = 52, 520
    bw, bh = W-104, 830
    # window body
    draw.rectangle([bx, by, bx+bw, by+bh], fill=(22, 34, 22))
    draw.rectangle([bx, by, bx+bw, by+46], fill=(38, 56, 38))

    # traffic lights
    for i, col in enumerate([(255,95,87),(255,189,46),(40,201,65)]):
        draw.ellipse([bx+16+i*28-8, by+23-8, bx+16+i*28+8, by+23+8], fill=col)

    tabs = [
        "best protein intake on glp-1",
        "muscle loss on glp-1",
        "how much protein per day",
        "protein timing",
        "whey or plant protein",
        "...and 4 more",
    ]
    row_h = 128
    for i, tab in enumerate(tabs):
        ry = by + 46 + i*row_h
        bg = (30, 46, 30) if i % 2 == 0 else (22, 34, 22)
        draw.rectangle([bx+2, ry, bx+bw-2, ry+row_h-2], fill=bg)
        draw.line([(bx+2, ry+row_h-2), (bx+bw-2, ry+row_h-2)], fill=(50,70,50), width=1)
        draw.text((bx+20, ry + (row_h - text_h(draw,"Ag",f_tab))//2), tab, font=f_tab, fill=WHITE)
        draw.text((bx+bw-42, ry + (row_h - text_h(draw,"Ag",f_tab))//2), "×", font=f_tab, fill=(130,150,130))

    img.save(f"{OUT}/slide_02.png")
    print("✓ Slide 2")

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 3 — "Every search creates 20 more opinions."
# ═══════════════════════════════════════════════════════════════════════════
def slide3():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 3, dark_bg=False)

    f_head = oswald(100)
    f_hl   = oswald(100)
    f_bub  = inter_bold(30)
    f_more = inter(30)

    draw.text((52, 140), "Every search", font=f_head, fill=DARK)
    draw.text((52, 250), "creates", font=f_head, fill=DARK)

    hl_y = 368
    hl_text = "20 more opinions."
    bb = draw.textbbox((52, hl_y), hl_text, font=f_hl)
    draw.rectangle([bb[0]-10, bb[1]-8, bb[2]+10, bb[3]+8], fill=LIME)
    draw.text((52, hl_y), hl_text, font=f_hl, fill=DARK)

    # Speech bubbles — (text, x, y, width)
    bubbles = [
        ("THIS WORKED\nFOR ME",  52,  530, 280),
        ("NOT TRUE",             620, 530, 230),
        ("TRY THIS",             380, 660, 210),
        ("DO THIS\nINSTEAD",     680, 660, 230),
        ("IT DEPENDS",           52,  800, 260),
        ("NOPE",                 560, 810, 160),
        ("THIS IS KEY",          52,  960, 250),
        ("ACTUALLY...",          470, 960, 260),
    ]

    for text, bx, by, bw in bubbles:
        lines = text.split("\n")
        line_h = text_h(draw, "Ag", f_bub) + 6
        max_lw = max(text_w(draw, l, f_bub) for l in lines)
        pad = 18
        box_w = max(max_lw + pad*2, bw)
        box_h = len(lines) * line_h + pad*2
        box = [bx, by, bx+box_w, by+box_h]
        draw.rounded_rectangle(box, radius=14, fill=WHITE, outline=DARK, width=2)
        ty = by + pad
        for ln in lines:
            draw.text((bx+pad, ty), ln, font=f_bub, fill=DARK)
            ty += line_h

    draw.text((52, 1110), "...AND MORE", font=f_more, fill=(130,140,120))

    img.save(f"{OUT}/slide_03.png")
    print("✓ Slide 3")

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 4 — "Every opinion creates 30 more questions."
# ═══════════════════════════════════════════════════════════════════════════
def slide4():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 4, dark_bg=False)

    f_head = oswald(100)
    f_hl   = oswald(100)
    f_list = inter(32)

    draw.text((52, 140), "Every opinion", font=f_head, fill=DARK)
    draw.text((52, 250), "creates", font=f_head, fill=DARK)

    # LIME highlight (not yellow — fixed)
    hl_y = 368
    hl_text = "30 more questions."
    bb = draw.textbbox((52, hl_y), hl_text, font=f_hl)
    draw.rectangle([bb[0]-10, bb[1]-8, bb[2]+10, bb[3]+8], fill=LIME)
    draw.text((52, hl_y), hl_text, font=f_hl, fill=DARK)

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

    qx, qy, qlh = 60, 530, 80
    for q in questions:
        draw.text((qx, qy), q, font=f_list, fill=DARK)
        qy += qlh

    # curly bracket
    brace_x = 820
    t = 530
    b = 530 + len(questions)*qlh - qlh//2
    mid = (t + b) // 2
    lw = 4
    # top arm
    draw.line([(brace_x+24, t), (brace_x, t)], fill=DARK, width=lw)
    draw.line([(brace_x, t), (brace_x, mid-36)], fill=DARK, width=lw)
    draw.arc([(brace_x-24, mid-72), (brace_x+24, mid)], start=270, end=0, fill=DARK, width=lw)
    # bottom arm
    draw.line([(brace_x+24, b), (brace_x, b)], fill=DARK, width=lw)
    draw.line([(brace_x, b), (brace_x, mid+36)], fill=DARK, width=lw)
    draw.arc([(brace_x-24, mid), (brace_x+24, mid+72)], start=0, end=90, fill=DARK, width=lw)

    # question mark
    f_q = oswald(90)
    draw.text((brace_x + 36, mid - 55), "?", font=f_q, fill=DARK)

    img.save(f"{OUT}/slide_04.png")
    print("✓ Slide 4")

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 5 — "Especially when it comes to your health."
# ═══════════════════════════════════════════════════════════════════════════
def slide5():
    img = Image.new("RGB", (W, H), GREEN)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 5, dark_bg=True)

    f = oswald(86)
    lines = ["Especially", "when it comes", "to your health."]
    lh = 106
    total = len(lines) * lh
    ty = (H - total) // 2 - 20

    # calc bounding box of all lines for oval
    max_lw = max(text_w(draw, l, f) for l in lines)
    pad_x, pad_y = 70, 54
    ow = max_lw + pad_x*2
    oh = total + pad_y*2
    ox = (W - ow)//2
    oy = ty - pad_y

    # sketchy double oval
    sketchy_oval(draw, ox, oy, ow, oh, LIME, lw=5, seed=10)
    sketchy_oval(draw, ox-8, oy-8, ow+16, oh+16, LIME, lw=3, seed=20)

    # text
    ty_draw = ty
    for ln in lines:
        lw = text_w(draw, ln, f)
        draw.text(((W - lw)//2, ty_draw), ln, font=f, fill=WHITE)
        ty_draw += lh

    img.save(f"{OUT}/slide_05.png")
    print("✓ Slide 5")

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 6 — "Especially when it comes to GLP-1."
# ═══════════════════════════════════════════════════════════════════════════
def slide6():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 6, dark_bg=False)

    f = oswald(86)
    lines = ["Especially", "when it comes", "to GLP-1."]
    lh = 106
    total = len(lines) * lh
    ty = (H - total) // 2 - 60

    max_lw = max(text_w(draw, l, f) for l in lines)
    pad_x, pad_y = 70, 54
    ow = max_lw + pad_x*2
    oh = total + pad_y*2
    ox = (W - ow)//2
    oy = ty - pad_y

    # sketchy oval (dark, cream bg)
    sketchy_oval(draw, ox, oy, ow, oh, DARK, lw=5, seed=30)
    sketchy_oval(draw, ox-6, oy-6, ow+12, oh+12, DARK, lw=2, seed=40)

    ty_draw = ty
    for ln in lines:
        lw = text_w(draw, ln, f)
        draw.text(((W - lw)//2, ty_draw), ln, font=f, fill=DARK)
        ty_draw += lh

    # scribble underlines below oval
    uy = oy + oh + 30
    cx = W // 2
    random.seed(5)
    for i in range(3):
        uw = 300 - i*30
        ux = cx - uw//2 + random.randint(-10, 10)
        jitter = random.randint(-4, 4)
        draw.line([(ux, uy+jitter), (ux+uw, uy+i*5+jitter)], fill=LIME, width=6-i)
        uy += 18

    img.save(f"{OUT}/slide_06.png")
    print("✓ Slide 6")

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 7 — "The problem isn't information anymore."
# ═══════════════════════════════════════════════════════════════════════════
def slide7():
    img = Image.new("RGB", (W, H), GREEN)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 7, dark_bg=True)

    f_head = oswald(130)
    f_body = inter(36)

    y = 160
    draw.text((52, y), "The problem", font=f_head, fill=WHITE); y += 148
    draw.text((52, y), "isn't", font=f_head, fill=WHITE);       y += 148

    # "information" with sketchy oval
    info_text = "information"
    draw.text((52, y), info_text, font=f_head, fill=WHITE)
    bb = draw.textbbox((52, y), info_text, font=f_head)
    sketchy_oval(draw, bb[0]-22, bb[1]-16, bb[2]-bb[0]+44, bb[3]-bb[1]+32, WHITE, lw=4, seed=50)
    y += 148
    draw.text((52, y), "anymore.", font=f_head, fill=WHITE)

    # divider
    y_div = y + 170
    draw.line([(52, y_div), (W-52, y_div)], fill=(255,255,255,40), width=1)

    # circled "i" with body text
    f_i = inter_bold(24)
    r = 20
    ix, iy = 62, y_div + 50
    draw.ellipse([ix-r, iy-r, ix+r, iy+r], outline=WHITE, width=2)
    iw = text_w(draw, "i", f_i)
    draw.text((ix - iw//2, iy - text_h(draw,"i",f_i)//2 - 2), "i", font=f_i, fill=WHITE)
    draw_wrapped(draw, "We have more of it than we can consume.", ix+r+16, iy - text_h(draw,"Ag",f_body)//2, W-140, f_body, (195,210,195))

    img.save(f"{OUT}/slide_07.png")
    print("✓ Slide 7")

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 8 — "The problem is figuring out what actually matters."
# ═══════════════════════════════════════════════════════════════════════════
def slide8():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 8, dark_bg=False)

    f_head = oswald(100)
    f_hl   = oswald(100)
    f_body = inter(36)

    y = 140
    draw.text((52, y), "The problem is", font=f_head, fill=DARK); y += 118
    draw.text((52, y), "figuring out what", font=f_head, fill=DARK); y += 118

    # "actually matters." — UNDERLINE not box (fixed!)
    am_text = "actually matters."
    draw.text((52, y), am_text, font=f_hl, fill=DARK)
    bb = draw.textbbox((52, y), am_text, font=f_hl)
    # thick lime underline
    uy = bb[3] + 8
    draw.line([(52, uy), (bb[2], uy)], fill=LIME, width=8)
    draw.line([(52+10, uy+16), (bb[2]-14, uy+16)], fill=LIME, width=5)

    # crosshair / target
    cx, cy = W//2, 850
    r1, r2, r3 = 110, 64, 14
    draw.ellipse([cx-r1, cy-r1, cx+r1, cy+r1], outline=DARK, width=4)
    draw.ellipse([cx-r2, cy-r2, cx+r2, cy+r2], outline=DARK, width=4)
    draw.ellipse([cx-r3, cy-r3, cx+r3, cy+r3], fill=DARK)
    ext = 50
    draw.line([(cx-r1-ext, cy), (cx-r3, cy)], fill=DARK, width=3)
    draw.line([(cx+r3, cy), (cx+r1+ext, cy)], fill=DARK, width=3)
    draw.line([(cx, cy-r1-ext), (cx, cy-r3)], fill=DARK, width=3)
    draw.line([(cx, cy+r3), (cx, cy+r1+ext)], fill=DARK, width=3)

    # divider
    draw.line([(52, 1020), (W-52, 1020)], fill=(0,0,0,30), width=1)

    draw.text((52, 1060), "We don't need more. We need clarity.", font=f_body, fill=(80,100,80))

    img.save(f"{OUT}/slide_08.png")
    print("✓ Slide 8")

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 9 — "We've become obsessed with solving that."
# ═══════════════════════════════════════════════════════════════════════════
def slide9():
    img = Image.new("RGB", (W, H), GREEN)
    draw = ImageDraw.Draw(img)
    draw_slide_num(draw, 9, dark_bg=True)

    f_head    = oswald(118)
    f_recomp  = oswald(128)
    f_sub     = inter(28)

    y = 160
    draw.text((52, y), "We've become", font=f_head, fill=WHITE); y += 136

    # "obsessed" with oval
    obs = "obsessed"
    draw.text((52, y), obs, font=f_head, fill=WHITE)
    bb = draw.textbbox((52, y), obs, font=f_head)
    sketchy_oval(draw, bb[0]-22, bb[1]-16, bb[2]-bb[0]+44, bb[3]-bb[1]+32, WHITE, lw=4, seed=60)
    y += 136

    draw.text((52, y), "with solving", font=f_head, fill=WHITE); y += 136
    draw.text((52, y), "that.", font=f_head, fill=WHITE)
    bb_that = draw.textbbox((52, y), "that.", font=f_head)

    # underline "that."
    uy = bb_that[3] + 10
    draw.line([(52, uy), (bb_that[2]+10, uy)], fill=LIME, width=6)
    draw.line([(52+15, uy+14), (bb_that[2]-10, uy+14)], fill=LIME, width=4)

    # Torn paper lime strip at bottom
    strip_y = H - 400
    random.seed(99)
    tear_pts = [(0, strip_y + 10)]
    for x in range(0, W + 50, 30):
        jitter = random.randint(-22, 22)
        tear_pts.append((x, strip_y + jitter))
    tear_pts.append((W, strip_y + 10))
    tear_pts.append((W, H))
    tear_pts.append((0, H))
    draw.polygon(tear_pts, fill=LIME)

    # "Recompose"
    recomp_text = "Recompose"
    tw = text_w(draw, recomp_text, f_recomp)
    rx = (W - tw) // 2
    draw.text((rx, strip_y + 55), recomp_text, font=f_recomp, fill=BLACK)

    # tagline
    tag = "RETHINK. REBUILD. RECOMPOSE."
    tw2 = text_w(draw, tag, f_sub)
    draw.text(((W - tw2)//2, strip_y + 210), tag, font=f_sub, fill=(40, 60, 20))

    img.save(f"{OUT}/slide_09.png")
    print("✓ Slide 9")

# ── Run all ──────────────────────────────────────────────────────────────────
slide1()
slide2()
slide3()
slide4()
slide5()
slide6()
slide7()
slide8()
slide9()
print("\nAll 9 slides done →", OUT)

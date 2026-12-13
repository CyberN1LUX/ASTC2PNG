#!/usr/bin/env python3
"""Generate README banner + demo images for the ASTC→PNG Converter repo."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(OUT, exist_ok=True)

def font(path_names, size):
    for n in path_names:
        try:
            return ImageFont.truetype(n, size)
        except Exception:
            pass
    return ImageFont.load_default(size=size)

F_BOLD  = lambda s: font(["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                          "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"], s)
F_REG   = lambda s: font(["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                          "/usr/share/fonts/truetype/freefont/FreeSans.ttf"], s)
F_MONO  = lambda s: font(["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"], s)

BLUE   = (59, 130, 246)
INDIGO = (79, 72, 200)
DARK   = (15, 23, 42)
DARK2  = (30, 41, 59)
CYAN   = (34, 211, 238)
ORANGE = (249, 115, 22)
GREEN  = (34, 197, 94)
GRAY   = (148, 163, 184)
WHITE  = (248, 250, 252)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def vgrad(img, c1, c2):
    d = ImageDraw.Draw(img)
    w, h = img.size
    for y in range(h):
        d.line([(0, y), (w, y)], fill=lerp(c1, c2, y / max(1, h - 1)))

def rounded(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)

# ------------------------------------------------------------------ #
# 1. BANNER
# ------------------------------------------------------------------ #
W, H = 1280, 400
banner = Image.new("RGB", (W, H), DARK)
vgrad(banner, (17, 24, 48), (49, 46, 129))
d = ImageDraw.Draw(banner, "RGBA")

random.seed(7)
for _ in range(26):
    x, y = random.randint(0, W), random.randint(0, H)
    r = random.randint(6, 90)
    col = random.choice([BLUE, CYAN, ORANGE, INDIGO])
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (22,), outline=col + (40,), width=2)

d.text((70, 92), "ASTC → PNG Converter", font=F_BOLD(64), fill=WHITE)
d.text((72, 178), "Free Fire icon & texture toolkit  •  Flask web app + REST API",
       font=F_REG(26), fill=(196, 205, 230))

badges = [("Python 3.11", GREEN), ("Flask", BLUE), ("astcenc", ORANGE),
          ("Pillow", CYAN), ("Render-ready", INDIGO)]
bx = 72
by = 252
for label, col in badges:
    fnt = F_BOLD(19)
    tw = d.textlength(label, font=fnt)
    rounded(d, [bx, by, bx + tw + 34, by + 40], 20, fill=col + (60,), outline=col + (200,), width=2)
    d.text((bx + 17, by + 9), label, font=fnt, fill=WHITE)
    bx += tw + 52

def astc_block(img_d, x, y, s, alpha=230):
    img_d.rounded_rectangle([x, y, x + s, y + s], 14, fill=(90, 70, 160, alpha),
                            outline=(160, 140, 240, alpha), width=3)
    bs = s // 4
    for i in range(4):
        for j in range(4):
            shade = 60 + ((i * 4 + j) * 12) % 140
            img_d.rectangle([x + 10 + i * (bs - 2), y + 10 + j * (bs - 2),
                             x + 10 + i * (bs - 2) + bs - 6, y + 10 + j * (bs - 2) + bs - 6],
                            fill=(120 + shade // 2, 90 + shade // 3, 200, alpha))

def png_block(img_d, x, y, s, alpha=230):
    img_d.rounded_rectangle([x, y, x + s, y + s], 14, fill=(30, 58, 138, alpha),
                            outline=(96, 165, 250, alpha), width=3)
    cx, cy = x + s // 2, y + s // 2
    img_d.polygon([(x + 18, y + s - 18), (cx - 6, cy - 4), (x + s - 26, y + s - 18)],
                  fill=(52, 211, 153, alpha))
    img_d.polygon([(cx + 4, y + s - 18), (cx + 26, cy + 8), (x + s - 16, y + s - 18)],
                  fill=(110, 231, 183, alpha))
    img_d.ellipse([x + s - 46, y + 16, x + s - 24, y + 38], fill=(250, 204, 21, alpha))

ax, ay, asz = 900, 120, 150
astc_block(d, ax, ay, asz)
d.text((ax + asz // 2, ay + asz + 14), ".astc", font=F_BOLD(24), fill=(203, 190, 255), anchor="ma")
ayc = ay + asz // 2
d.line([ax + asz + 26, ayc, ax + asz + 96, ayc], fill=(255, 255, 255, 220), width=6)
d.polygon([(ax + asz + 96, ayc - 14), (ax + asz + 122, ayc), (ax + asz + 96, ayc + 14)],
          fill=(255, 255, 255, 220))
d.text((ax + asz + 74, ayc - 34), "astcenc", font=F_REG(18), fill=(186, 230, 253), anchor="ms")
png_block(d, ax + asz + 150, ay, asz)
d.text((ax + asz * 1.5 + 150, ay + asz + 14), ".png", font=F_BOLD(24), fill=(147, 197, 253), anchor="ma")

banner.save(os.path.join(OUT, "banner.png"), optimize=True)

# ------------------------------------------------------------------ #
# 2. DEMO — sample ASTC-like compressed block image + decoded PNG
# ------------------------------------------------------------------ #
def make_sample_icon(size=256, seed=42):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    pal = [(250, 204, 21), (249, 115, 22), (236, 72, 153), (59, 130, 246),
           (16, 185, 129), (139, 92, 246)]
    dd.rounded_rectangle([8, 8, size - 8, size - 8], 40, fill=(30, 41, 59, 255))
    cx = cy = size // 2
    pts = [(cx, 40), (cx + 78, 100), (cx + 52, size - 46), (cx - 52, size - 46), (cx - 78, 100)]
    dd.polygon(pts, fill=pal[seed % len(pal)])
    dd.polygon([pts[0], pts[1], (cx, 120)], fill=lerp(pal[seed % len(pal)], (255, 255, 255), .35) + (255,))
    dd.polygon([pts[4], pts[0], (cx, 120)], fill=lerp(pal[seed % len(pal)], (0, 0, 0), .25) + (255,))
    dd.polygon([(cx - 52, size - 46), (cx + 52, size - 46), (cx, 120)],
               fill=lerp(pal[seed % len(pal)], (0, 0, 0), .12) + (255,))
    dd.line([pts[0], (cx, 120)], fill=(255, 255, 255, 160), width=3)
    dd.line([(cx, 120), pts[1]], fill=(255, 255, 255, 120), width=3)
    dd.line([(cx, 120), pts[4]], fill=(255, 255, 255, 120), width=3)
    return im

def astc_pixelate(icon, block=8):
    w, h = icon.size
    small = icon.resize((max(1, w // block), max(1, h // block)), Image.BILINEAR).resize((w, h), Image.NEAREST)
    dd = ImageDraw.Draw(small, "RGBA")
    for x in range(0, w, block):
        dd.line([(x, 0), (x, h)], fill=(255, 255, 255, 26), width=1)
    for y in range(0, h, block):
        dd.line([(0, y), (w, y)], fill=(255, 255, 255, 26), width=1)
    return small

demo = Image.new("RGB", (1000, 420), DARK)
vgrad(demo, (15, 23, 42), (24, 32, 60))
d = ImageDraw.Draw(demo, "RGBA")
d.text((500, 34), "What happens under the hood", font=F_BOLD(34), fill=WHITE, anchor="mm")

icon = make_sample_icon(256, seed=2)
comp = astc_pixelate(icon, 16)

def card(img, x, title, sub, ring):
    pad = 18
    rounded(d, [x - pad, 78, x + 256 + pad, 334], 18, fill=DARK2, outline=ring, width=3)
    img_c = Image.new("RGBA", (256, 256), (40, 44, 60, 255))
    img_c.alpha_composite(img)
    demo.paste(img_c.convert("RGB"), (x, 96))
    d.text((x + 128, 372), title, font=F_BOLD(24), fill=ring, anchor="mm")
    d.text((x + 128, 400), sub, font=F_REG(17), fill=GRAY, anchor="mm")

card(comp, 90,  "input_8102_rgb.astc", "ASTC 6×6 • GPU block-compressed", (167, 139, 250))
card(icon,  380, "converted to TGA → PNG", "decoded via astcenc -dl/-ds/-dh/-dH", (96, 165, 250))

icon2 = make_sample_icon(256, seed=4)
card(icon2, 670, "item 8105 → 8105.png", "preview thumbnail ≤ 200px", (52, 211, 153))

for xa in (362, 652):
    d.line([xa, 206, xa + 14, 206], fill=WHITE, width=5)
    d.polygon([(xa + 14, 196), (xa + 30, 206), (xa + 14, 216)], fill=WHITE)

demo.save(os.path.join(OUT, "demo-conversion.png"), optimize=True)

# ------------------------------------------------------------------ #
# 3. ARCHITECTURE DIAGRAM
# ------------------------------------------------------------------ #
AW, AH = 1100, 640
arch = Image.new("RGB", (AW, AH), WHITE)
d = ImageDraw.Draw(arch, "RGBA")
d.rectangle([0, 0, AW, 70], fill=DARK)
d.text((AW // 2, 35), "Architecture Overview", font=F_BOLD(32), fill=WHITE, anchor="mm")

def node(x, y, w, h, title, lines, col, colname):
    rounded(d, [x, y, x + w, y + h], 14, fill=(241, 245, 249, 255), outline=col, width=3)
    d.rectangle([x, y, x + w, y + 40], fill=col)
    d.text((x + w // 2, y + 20), title, font=F_BOLD(21), fill=WHITE, anchor="mm")
    yy = y + 58
    for ln in lines:
        d.text((x + 16, yy), ln, font=F_REG(17), fill=(51, 65, 85))
        yy += 26
    if colname:
        d.text((x + w // 2, y + h + 22), colname, font=F_BOLD(17), fill=col, anchor="mm")

def arrow(x1, y1, x2, y2, label="", col=DARK2):
    d.line([x1, y1, x2, y2], fill=col, width=4)
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 14
    p1 = (x2 - L * math.cos(ang - .45), y2 - L * math.sin(ang - .45))
    p2 = (x2 - L * math.cos(ang + .45), y2 - L * math.sin(ang + .45))
    d.polygon([x2, y2, p1, p2], fill=col)
    if label:
        d.text(((x1 + x2) // 2, (y1 + y2) // 2 - 16), label, font=F_BOLD(16),
               fill=(71, 85, 105), anchor="mm")

node(40, 110, 250, 150, "Browser UI", ["Tailwind HTML form", "drag .astc files", "or type Item ID", "ZIP download btn"], BLUE, "templates/index.html")
node(40, 380, 250, 130, "Free Fire CDN", ["{id}_rgb.astc", "IconCDN endpoint", "(fetched by item id)"], ORANGE, "app.py · requests")
node(400, 110, 300, 260, "Flask App", ["/  ·  POST upload", "/fetch_id  ·  item lookup", "/download_zip  ·  batch ZIP", "/api/convert  ·  JSON/PNG", "/api/fetch  ·  PNG by id", "session  ·  flask-session"], INDIGO, "app.py")
node(810, 110, 250, 150, "astcenc CLI", ["-dl  LDR linear", "-ds  LDR sRGB", "-dh / -dH  HDR", "subprocess call"], GREEN, "bin/astcenc-avx2")
node(810, 380, 250, 130, "Pillow", ["TGA → PNG encode", "thumbnail ≤ 200px", "base64 preview", "zipfile bundling"], CYAN, "PIL.Image")

arrow(290, 185, 400, 185, "multipart / GET")
arrow(165, 380, 400, 330, "ASTC bytes")
arrow(700, 185, 810, 185, ".astc temp file")
arrow(935, 260, 935, 380, ".tga")
arrow(810, 445, 700, 330, "PNG bytes")
rounded(d, [420, 480, 680, 560], 12, fill=(254, 242, 232), outline=ORANGE, width=3)
d.text((550, 508), "Temp files", font=F_BOLD(19), fill=ORANGE, anchor="mm")
d.text((550, 534), "temp_<uuid>.astc / .tga", font=F_MONO(15), fill=(120, 80, 40), anchor="mm")
d.text((550, 590), "auto-deleted after every conversion (finally block)", font=F_REG(16), fill=GRAY, anchor="mm")

arch.save(os.path.join(OUT, "architecture.png"), optimize=True)

# ------------------------------------------------------------------ #
# 4. WORKFLOW FLOWCHART
# ------------------------------------------------------------------ #
FW, FH = 1150, 300
flow = Image.new("RGB", (FW, FH), DARK)
vgrad(flow, (15, 23, 42), (28, 25, 70))
d = ImageDraw.Draw(flow, "RGBA")
steps = [
    ("INPUT", ["Upload .astc files", "or enter Item ID"], BLUE),
    ("VALIDATE", ["magic bytes", "13 AB A1 5C ?"], ORANGE),
    ("DECODE", ["astcenc tries", "-dl → -ds → -dh → -dH"], GREEN),
    ("ENCODE", ["TGA → PNG", "via Pillow"], CYAN),
    ("OUTPUT", ["Preview grid +", "ZIP download"], (167, 139, 250)),
]
bw, bh = 190, 170
gap = (FW - 5 * bw) // 6
y0 = 75
for i, (title, lines, col) in enumerate(steps):
    x = gap + i * (bw + gap)
    rounded(d, [x, y0, x + bw, y0 + bh], 16, fill=(255, 255, 255, 14), outline=col, width=3)
    d.ellipse([x + bw // 2 - 24, y0 - 24, x + bw // 2 + 24, y0 + 24], fill=col)
    d.text((x + bw // 2, y0), str(i + 1), font=F_BOLD(26), fill=WHITE, anchor="mm")
    d.text((x + bw // 2, y0 + 44), title, font=F_BOLD(20), fill=col, anchor="mm")
    yy = y0 + 78
    for ln in lines:
        d.text((x + bw // 2, yy), ln, font=F_REG(16), fill=(203, 213, 225), anchor="mm")
        yy += 24
    if i < 4:
        xa = x + bw + 6
        d.line([xa, y0 + bh // 2, xa + gap - 12, y0 + bh // 2], fill=(255, 255, 255, 190), width=5)
        d.polygon([(xa + gap - 12, y0 + bh // 2 - 9), (xa + gap + 2, y0 + bh // 2),
                   (xa + gap - 12, y0 + bh // 2 + 9)], fill=(255, 255, 255, 190))
d.text((FW // 2, FH - 26), "First profile that produces a valid image wins — failures fall through to the next block profile",
       font=F_REG(17), fill=GRAY, anchor="mm")
flow.save(os.path.join(OUT, "workflow.png"), optimize=True)

# ------------------------------------------------------------------ #
# 5. API ENDPOINTS CARD
# ------------------------------------------------------------------ #
PW, PH = 1000, 470
api = Image.new("RGB", (PW, PH), DARK)
vgrad(api, (15, 23, 42), (20, 30, 58))
d = ImageDraw.Draw(api, "RGBA")
d.text((PW // 2, 40), "Endpoints at a glance", font=F_BOLD(32), fill=WHITE, anchor="mm")
rows = [
    ("GET",  "/",              "Converter web UI (HTML form)",         GREEN),
    ("POST", "/",              "Bulk convert uploaded .astc files",    GREEN),
    ("POST", "/fetch_id",      "Fetch + convert by Free Fire Item ID", BLUE),
    ("GET",  "/download_zip",  "Download all converted PNGs as ZIP",   BLUE),
    ("POST", "/api/convert",   "API: multipart upload -> PNG or ZIP",  ORANGE),
    ("GET",  "/api/fetch",     "API: ?item_id=NNNN -> PNG file",       ORANGE),
]
tw = PW - 120
rh = 56
y = 92
for m, path, desc, col in rows:
    rounded(d, [60, y, 60 + tw, y + rh - 10], 10, fill=(255, 255, 255, 12), outline=(51, 65, 85), width=1)
    mw = d.textlength(m, font=F_BOLD(18))
    rounded(d, [76, y + 8, 76 + mw + 26, y + rh - 18], 8, fill=col + (70,), outline=col, width=2)
    d.text((76 + (mw + 26) / 2, y + (rh - 10) / 2 - 1), m, font=F_BOLD(18), fill=WHITE, anchor="mm")
    d.text((76 + mw + 48, y + 14), path, font=F_MONO(20), fill=(125, 211, 252))
    d.text((420, y + 16), desc, font=F_REG(19), fill=(203, 213, 225))
    y += rh
api.save(os.path.join(OUT, "api-endpoints.png"), optimize=True)

# ------------------------------------------------------------------ #
# 6. REPO TREE
# ------------------------------------------------------------------ #
tree_txt = """/workspace
├── app.py                 # Flask app: routes, ASTC decode pipeline, API
├── templates/
│   └── index.html         # Tailwind UI: upload, item-id fetch, previews, ZIP
├── bin/
│   ├── astcenc-avx2       # Linux/macOS binaries (SSE2 / SSE4.1 / AVX2)
│   └── astcenc-*.exe      # Windows binaries
├── requirements.txt       # flask · Pillow · gunicorn · flask-session · requests
├── render.yaml            # Render.com blueprint (build + chmod + gunicorn)
├── vercel.json            # Vercel serverless config
├── runtime.txt            # python-3.11
├── wsgi.py / index.py     # WSGI entrypoints
└── docs/images/*.png      # this README's graphics"""
lines = tree_txt.split("\n")
th = 46 + len(lines) * 30
tree = Image.new("RGB", (900, th), (13, 17, 23))
d = ImageDraw.Draw(tree)
rounded(d, [10, 10, 890, th - 10], 12, fill=(17, 24, 39), outline=(55, 65, 81), width=2)
for i, c in enumerate([(248, 113, 113), (251, 191, 36), (74, 222, 128)]):
    d.ellipse([34 + i * 30, 28, 50 + i * 30, 44], fill=c)
yy = 60
for ln in lines:
    code, _, comment = ln.partition("#")
    d.text((34, yy), code.rstrip(), font=F_MONO(19), fill=(226, 232, 240))
    if comment:
        d.text((34 + d.textlength(code.rstrip(), font=F_MONO(19)), yy), "# " + comment.strip(),
               font=F_MONO(19), fill=(100, 116, 139))
    yy += 30
tree.save(os.path.join(OUT, "project-tree.png"), optimize=True)

print("done:", sorted(os.listdir(OUT)))

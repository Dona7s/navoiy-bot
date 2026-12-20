"""Kirish rasmi: "Saroy" uslubi, 2-versiya (boyroq naqsh, oltin gradient). Ishlatish: python tools/welcome_saroy.py tools/fonts/ assets/welcome.jpg"""
import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = sys.argv[1] if len(sys.argv) > 1 else str(__import__("pathlib").Path(__file__).resolve().parent / "fonts") + "/"
S = 2                      # 2x chizib, keyin kichraytiramiz (tiniq chiziqlar)
W, H = 1280 * S, 720 * S
NAVY = (7, 20, 48); LAPIS = (20, 52, 112); DEEP = (11, 30, 70)
GOLD_D = (168, 122, 52); GOLD = (214, 174, 96); GOLD_L = (247, 226, 168); TURQ = (34, 168, 178); TURQ_D = (18, 110, 122)
CREAM = (250, 244, 228)

# Rang palitralari: python tools/welcome_portrait.py PORTRET.jpg chiqish.jpg  (PALETTE ni tanlang)
PALETTES = {
    "lapis":   dict(bg1=(34, 74, 150), bg2=(7, 20, 48), pattern=(60, 100, 170), vig=(3, 10, 28), deep=(11, 30, 70),
                    title=(250, 244, 228), sub=(222, 230, 245), muted=(160, 182, 218), tag=(247, 226, 168), shadow=0.6),
    "zumrad":  dict(bg1=(20, 112, 92), bg2=(3, 36, 30), pattern=(46, 150, 122), vig=(1, 16, 13), deep=(6, 48, 40),
                    title=(250, 244, 228), sub=(220, 240, 230), muted=(150, 200, 180), tag=(247, 226, 168), shadow=0.6),
    "bordo":   dict(bg1=(132, 30, 48), bg2=(42, 6, 14), pattern=(176, 62, 80), vig=(18, 2, 5), deep=(66, 12, 24),
                    title=(250, 244, 228), sub=(245, 222, 222), muted=(215, 165, 165), tag=(247, 226, 168), shadow=0.6),
    "ivory":   dict(bg1=(252, 246, 234), bg2=(226, 208, 178), pattern=(200, 176, 138), vig=(196, 172, 136), deep=(118, 58, 36),
                    title=(70, 32, 20), sub=(96, 58, 40), muted=(130, 100, 78), tag=(110, 70, 30), shadow=0.15,
                    dark_gold=True),
    "firuza":  dict(bg1=(18, 112, 140), bg2=(6, 30, 60), pattern=(52, 182, 196), vig=(2, 12, 28), deep=(8, 42, 72),
                    title=(250, 244, 228), sub=(214, 238, 242), muted=(150, 198, 208), tag=(247, 226, 168), shadow=0.6),
    "firuza_oq": dict(bg1=(253, 253, 250), bg2=(206, 234, 234), pattern=(36, 160, 170), vig=(186, 220, 222), deep=(12, 92, 112),
                    title=(14, 52, 70), sub=(30, 82, 98), muted=(90, 126, 136), tag=(13, 111, 134), shadow=0.15,
                    dark_gold=True),
    # O'zbekiston bayrog'i: ko'k #0099B5, oq, yashil #1EB53A, qizil chiziqlar #CE1126
    "bayroq":  dict(bg1=(255, 255, 255), bg2=(220, 238, 244), pattern=(0, 153, 181), vig=(200, 226, 234), deep=(0, 112, 140),
                    title=(12, 45, 72), sub=(20, 78, 104), muted=(88, 122, 136), tag=(0, 122, 150), shadow=0.15,
                    dark_gold=True, flag=True),
    # Yumshoq havorang: oqish-havorang fon, to'q siyohrang-ko'k matn va oltin bezaklar (Telegram ko'kidan farqli)
    "havo":    dict(bg1=(247, 251, 255), bg2=(206, 225, 243), pattern=(122, 160, 204), vig=(182, 206, 231), deep=(30, 54, 98),
                    title=(26, 46, 80), sub=(56, 80, 114), muted=(108, 126, 150), tag=(30, 54, 98), shadow=0.15,
                    dark_gold=True, plain=True),
    "osmon":   dict(bg1=(240, 248, 254), bg2=(190, 222, 245), pattern=(120, 176, 222), vig=(150, 192, 228), deep=(22, 66, 110),
                    title=(18, 53, 84), sub=(40, 84, 122), muted=(92, 128, 160), tag=(31, 103, 168), shadow=0.15,
                    dark_gold=True),
}
P = PALETTES["lapis"]


def use_palette(name: str) -> None:
    global P, DEEP
    P = PALETTES[name]
    DEEP = P["deep"]

def F(name, size, w=None):
    f = ImageFont.truetype(FD + name, size * S)
    if w: f.set_variation_by_axes([w])
    return f

def star(cx, cy, r, inner=0.62, n=8, rot=0.0):
    return [(cx + (r if i % 2 == 0 else r * inner) * math.cos(math.pi / n * i - math.pi / 2 + rot),
             cy + (r if i % 2 == 0 else r * inner) * math.sin(math.pi / n * i - math.pi / 2 + rot)) for i in range(2 * n)]

def gold_fill(size, vertical=True):
    """Metall oltin gradient."""
    w, h = size
    g = Image.new("RGB", (1, 256))
    stops = [(0, GOLD_D), (0.35, GOLD_L), (0.55, GOLD), (0.8, GOLD_D), (1, GOLD)]
    if P.get("flag"):  # bayroq uslubi: oltin o'rniga bayroqdagi ko'k (#0099B5)
        stops = [(0, (0, 104, 132)), (0.4, (0, 153, 181)), (0.6, (24, 132, 160)), (1, (0, 96, 124))]
    elif P.get("dark_gold"):  # och fonda o'qilishi uchun to'qroq oltin
        stops = [(0, (112, 72, 24)), (0.4, (170, 120, 44)), (0.6, (138, 92, 34)), (1, (104, 66, 22))]
    for y in range(256):
        t = y / 255
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a)
                g.putpixel((0, y), tuple(int(ca[i] * (1 - k) + cb[i] * k) for i in range(3)))
                break
    return g.resize((w, h)) if vertical else g.rotate(90, expand=True).resize((w, h))

def paste_gold(img, mask, glow=True):
    if glow and not P.get("dark_gold"):
        halo = mask.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda v: int(v * 0.45))
        img.paste(Image.new("RGB", img.size, (230, 180, 90)), (0, 0), halo)
    bbox = mask.getbbox()
    if not bbox: return
    g = Image.new("RGB", img.size, GOLD)
    g.paste(gold_fill((bbox[2] - bbox[0], bbox[3] - bbox[1])), bbox[:2])
    img.paste(g, (0, 0), mask)

def paste_grad(img, mask, top, bottom):
    """Maskani yuqoridan pastga ikki rangli gradient bilan bo'yash."""
    bbox = mask.getbbox()
    if not bbox: return
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    g = Image.new("RGB", (1, 2)); g.putpixel((0, 0), top); g.putpixel((0, 1), bottom)
    layer = Image.new("RGB", img.size, top)
    layer.paste(g.resize((w, h), Image.BILINEAR), bbox[:2])
    img.paste(layer, (0, 0), mask)

def fit(text, name, size, w, max_w):
    """Matn max_w ga sig'maguncha shriftni kichraytiradi."""
    while size > 20:
        f = F(name, size, w)
        if ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return F(name, size, w)

def text_mask(xy, text, font, spacing=0, anchor="la"):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    if spacing:
        x, y = xy
        for c in text:
            d.text((x, y), c, font=font, fill=255); x += d.textlength(c, font=font) + spacing * S
    else:
        d.text(xy, text, font=font, fill=255, anchor=anchor)
    return m

def background():
    img = Image.new("RGB", (W, H))
    # radial gradient (medalyon atrofida yorug'roq)
    cx, cy = 0.27 * W, 0.5 * H
    small = Image.new("RGB", (320, 180)); px = small.load()
    for y in range(180):
        for x in range(320):
            t = min(1, math.hypot((x / 320 * W - cx) / W, (y / 180 * H - cy) / H) * 1.35)
            c1, c2 = P["bg1"], P["bg2"]
            px[x, y] = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
    img = small.resize((W, H), Image.BICUBIC)
    # girih naqsh to'ri
    pat = Image.new("L", (W, H), 0); d = ImageDraw.Draw(pat)
    step = 96 * S
    for gy in range(-1, H // step + 2):
        for gx in range(-1, W // step + 2):
            x, y = gx * step, gy * step
            d.polygon(star(x, y, 30 * S, 0.62), outline=255, width=S)
            d.polygon(star(x + step / 2, y + step / 2, 14 * S, 0.5, n=4, rot=math.pi / 4), outline=255, width=S)
            d.line([x + 30 * S, y, x + step - 30 * S, y], fill=110, width=S)
            d.line([x, y + 30 * S, x, y + step - 30 * S], fill=110, width=S)
    if not P.get("plain"):  # "plain" — fonda naqsh yo'q
        img.paste(Image.new("RGB", (W, H), P["pattern"]), (0, 0), pat.point(lambda v: int(v * 0.22)))
    # vinyetka
    vig = Image.new("L", (W, H), 0); ImageDraw.Draw(vig).ellipse([-W * 0.25, -H * 0.35, W * 1.25, H * 1.35], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120 * S))
    img = Image.composite(img, Image.new("RGB", (W, H), P["vig"]), vig)
    return img

def frame(img):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    p = 30 * S
    d.rectangle([p, p, W - p, H - p], outline=255, width=3 * S)
    d.rectangle([p + 10 * S, p + 10 * S, W - p - 10 * S, H - p - 10 * S], outline=200, width=S)
    for (cx, cy, sx, sy) in [(p, p, 1, 1), (W - p, p, -1, 1), (p, H - p, 1, -1), (W - p, H - p, -1, -1)]:
        # burchak naqshi: kvadrat ichida yulduz + yoysimon chiziqlar
        d.polygon(star(cx, cy, 24 * S, 0.5), fill=255)
        d.polygon(star(cx, cy, 11 * S, 0.5), fill=0)
        for k in (60, 90):
            r = k * S
            box = [cx - r, cy - r, cx + r, cy + r]
            start = {(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[(sx, sy)]
            d.arc(box, start, start + 90, fill=230, width=2 * S)
    paste_gold(img, m, glow=False)

def lens(cx, cy, a, r_in, r_out, hw, steps=24):
    """Uchli bodomsimon gulbarg (islimiy)."""
    ux, uy = math.sin(a), -math.cos(a); vx, vy = -uy, ux
    left, right = [], []
    for i in range(steps + 1):
        t = i / steps; r = r_in + (r_out - r_in) * t; w = hw * math.sin(math.pi * t) ** 0.8
        left.append((cx + ux * r + vx * w, cy + uy * r + vy * w)); right.append((cx + ux * r - vx * w, cy + uy * r - vy * w))
    return left + right[::-1]

def petal_layer(cx, cy, r_out, r_in, n, width, color, rot=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(n):
        d.polygon(lens(cx, cy, 2 * math.pi * k / n + rot, r_in, r_out, width), fill=color)
    return lay

def medallion(img, cx, cy, R):
    base = img.convert("RGBA")
    # yumshoq nur
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([cx - R * 1.1, cy - R * 1.1, cx + R * 1.1, cy + R * 1.1], fill=120)
    base.paste(Image.new("RGBA", (W, H), (60, 120, 200, 255)), (0, 0), glow.filter(ImageFilter.GaussianBlur(60 * S)))
    # ichki disk
    disk = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(disk)
    dd.ellipse([cx - R * 0.93, cy - R * 0.93, cx + R * 0.93, cy + R * 0.93], fill=DEEP + (255,))
    base.alpha_composite(disk)
    # tashqi gulbarglar (islimiy rozetka)
    base.alpha_composite(petal_layer(cx, cy, R * 0.92, R * 0.68, 24, R * 0.07, TURQ_D + (255,), rot=math.pi / 24))
    base.alpha_composite(petal_layer(cx, cy, R * 0.88, R * 0.72, 24, R * 0.035, TURQ + (255,), rot=math.pi / 24))
    base.alpha_composite(petal_layer(cx, cy, R * 0.66, R * 0.44, 16, R * 0.06, (30, 70, 148, 255)))
    img.paste(base.convert("RGB"))
    # oltin chiziqlar (maska -> oltin gradient)
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for rr, w in [(R, 4), (R * 0.96, 1), (R * 0.665, 2), (R * 0.43, 2)]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=255, width=w * S)
    for k in range(72):  # nuqtali halqa
        a = 2 * math.pi * k / 72; x, y = cx + R * 0.98 * math.cos(a), cy + R * 0.98 * math.sin(a)
        d.ellipse([x - 2.2 * S, y - 2.2 * S, x + 2.2 * S, y + 2.2 * S], fill=255)
    for k in range(16):  # tashqi kichik yulduzlar
        a = 2 * math.pi * k / 16; x, y = cx + R * 1.09 * math.cos(a), cy + R * 1.09 * math.sin(a)
        d.polygon(star(x, y, 11 * S if k % 2 == 0 else 7 * S, 0.5, rot=a), fill=255)
    for k in range(24):
        d.polygon(lens(cx, cy, 2 * math.pi * k / 24 + math.pi / 24, R * 0.68, R * 0.92, R * 0.07), outline=255, width=S)
    d.polygon(star(cx, cy, R * 0.62, 0.72), outline=255, width=3 * S)
    d.polygon(star(cx, cy, R * 0.62, 0.72, rot=math.pi / 8), outline=255, width=2 * S)
    for k in range(8):  # girih chiziqlari
        a = 2 * math.pi * k / 8
        d.line([cx + R * 0.43 * math.cos(a), cy + R * 0.43 * math.sin(a), cx + R * 0.665 * math.cos(a), cy + R * 0.665 * math.sin(a)], fill=255, width=2 * S)
    d.polygon(star(cx, cy, R * 0.36, 0.6), fill=255)
    paste_gold(img, m)
    d2 = ImageDraw.Draw(img)
    d2.polygon(star(cx, cy, R * 0.30, 0.6), fill=TURQ_D)
    d2.polygon(star(cx, cy, R * 0.24, 0.55, rot=math.pi / 8), fill=DEEP)
    m2 = Image.new("L", (W, H), 0); ImageDraw.Draw(m2).polygon(star(cx, cy, R * 0.14, 0.5), fill=255)
    paste_gold(img, m2, glow=False)

def divider(img, x, y, length):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.line([x, y, x + length, y], fill=255, width=2 * S)
    mid = x + length / 2
    d.polygon(star(mid, y, 9 * S, 0.45, n=4), fill=255)
    d.ellipse([x + length + 6 * S, y - 3 * S, x + length + 12 * S, y + 3 * S], fill=255)
    paste_gold(img, m, glow=False)

def right_text(img, x0):
    """O'ng tomondagi yozuvlar: Alisher Navoiy nomidagi / Ta'lim va madaniyat markazi / Berlin / teglar."""
    max_w = W - 70 * S - x0
    paste_gold(img, text_mask((x0, 128 * S), "ALISHER NAVOIY NOMIDAGI", F("Montserrat[wght].ttf", 22, 600), spacing=6), glow=False)
    d = ImageDraw.Draw(img)
    title = fit("Ta'lim va madaniyat", "PlayfairDisplay[wght].ttf", 70, 700, max_w)
    for i, line in enumerate(["Ta'lim va madaniyat", "markazi"]):
        y = 166 * S + i * 84 * S
        sh = text_mask((x0 + 3 * S, y + 4 * S), line, title).filter(ImageFilter.GaussianBlur(6 * S))
        img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh.point(lambda v: int(v * P["shadow"])))
        d.text((x0, y), line, font=title, fill=P["title"])
    berlin = text_mask((x0 + 4 * S, 340 * S), "Berlin", F("PlayfairDisplay-Italic[wght].ttf", 56, 600))
    if P.get("flag"):  # bayroqdagi yashil
        paste_grad(img, berlin, (46, 196, 74), (16, 130, 44))
    else:
        paste_gold(img, berlin)
    divider(img, x0 + 4 * S, 440 * S, 250 * S)
    f = F("Montserrat[wght].ttf", 18, 600); x = x0 + 4 * S; y = 474 * S
    for tag in ["O'ZBEK TILI", "ADABIYOT", "MADANIYAT"]:
        tw = sum(d.textlength(c, font=f) + 3 * S for c in tag)
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle([x, y, x + tw + 34 * S, y + 42 * S], radius=21 * S, outline=255, width=2 * S)
        paste_gold(img, m, glow=False)
        xx = x + 17 * S
        for c in tag:
            d.text((xx, y + 11 * S), c, font=f, fill=P["tag"]); xx += d.textlength(c, font=f) + 3 * S
        x += tw + 50 * S
    d.text((x0 + 4 * S, 552 * S), "6–15 yoshli bolalar uchun", font=F("Montserrat[wght].ttf", 21, 400), fill=P["muted"])

def make(out):
    img = background()
    frame(img)
    medallion(img, int(0.235 * W), int(0.5 * H), int(222 * S))
    right_text(img, int(590 * S))
    img.resize((1280, 720), Image.LANCZOS).save(out, quality=93)

if __name__ == "__main__":
    make(sys.argv[2] if len(sys.argv) > 2 else "/tmp/designs/saroy2.jpg")
    print("ok")

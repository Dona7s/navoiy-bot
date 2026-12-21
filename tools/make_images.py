"""Bot rasmlarini yaratish (welcome banner, avatar, test kartochkalari).

Ishlatish:  python tools/make_images.py   (Pillow kerak: pip install pillow)
Natija: assets/ papkasi. O'z rasmlaringiz bo'lsa — shu nomdagi fayllarni almashtiring.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
F = "/usr/share/fonts/truetype"
SERIF_B = f"{F}/dejavu/DejaVuSerif-Bold.ttf"
SERIF = f"{F}/liberation/LiberationSerif-Regular.ttf"
SERIF_I = f"{F}/liberation/LiberationSerif-Italic.ttf"
SANS_B = f"{F}/dejavu/DejaVuSans-Bold.ttf"
SANS = f"{F}/dejavu/DejaVuSans.ttf"
EMOJI = f"{F}/noto/NotoColorEmoji.ttf"

LAPIS = (16, 42, 92)
LAPIS_D = (10, 28, 64)
TURQ = (38, 166, 176)
GOLD = (222, 178, 92)
CREAM = (250, 244, 230)


def star(draw, cx, cy, r, fill, outline=None, width=1):
    """8 qirrali yulduz (girih naqshi)."""
    pts = []
    for i in range(16):
        rr = r if i % 2 == 0 else r * 0.62
        a = math.pi / 8 * i - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(pts, fill=fill, outline=outline, width=width)


def tile_border(img, band=46, bg=LAPIS_D, c1=GOLD, c2=TURQ):
    w, h = img.size
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, band], fill=bg)
    d.rectangle([0, h - band, w, h], fill=bg)
    d.rectangle([0, 0, band, h], fill=bg)
    d.rectangle([w - band, 0, w, h], fill=bg)
    step = band
    for x in range(band // 2, w, step):
        for y in (band // 2, h - band // 2):
            star(d, x, y, band * 0.36, c1 if (x // step) % 2 == 0 else c2)
    for y in range(band // 2 + step, h - step, step):
        for x in (band // 2, w - band // 2):
            star(d, x, y, band * 0.36, c1 if (y // step) % 2 == 0 else c2)
    d.rectangle([band + 6, band + 6, w - band - 7, h - band - 7], outline=c1, width=3)


def center(d, y, text, font, fill, w):
    tw = d.textlength(text, font=font)
    d.text(((w - tw) / 2, y), text, font=font, fill=fill)


def emoji_img(ch: str, size: int) -> Image.Image:
    font = ImageFont.truetype(EMOJI, 109)
    tmp = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((10, 10), ch, font=font, embedded_color=True)
    tmp = tmp.crop(tmp.getbbox())
    ratio = size / max(tmp.size)
    return tmp.resize((int(tmp.width * ratio), int(tmp.height * ratio)), Image.LANCZOS)


WELCOME_STYLE = "A"  # kirish rasmi dizayni: A, B yoki C  (python tools/make_images.py B)


def avatar():
    s = 640
    img = Image.new("RGB", (s, s), LAPIS)
    d = ImageDraw.Draw(img)
    for i in range(12):
        a = math.pi / 6 * i
        star(d, s / 2 + 250 * math.cos(a), s / 2 + 250 * math.sin(a), 30, GOLD if i % 2 else TURQ)
    d.ellipse([110, 110, s - 110, s - 110], fill=LAPIS_D, outline=GOLD, width=8)
    star(d, s / 2, s / 2 - 30, 120, None, outline=GOLD, width=5)
    f = ImageFont.truetype(SERIF_B, 190)
    tw = d.textlength("N", font=f)
    d.text(((s - tw) / 2, s / 2 - 150), "N", font=f, fill=CREAM)
    center(d, s / 2 + 118, "BERLIN", ImageFont.truetype(SANS_B, 34), GOLD, s)
    img.save(OUT / "avatar.jpg", quality=92)


FONTS = Path(__file__).resolve().parent / "fonts"
NAVY = (28, 51, 96)
NAVY_L = (63, 95, 148)
GOLD_D = (154, 115, 48)
SKY1, SKY2 = (244, 249, 254), (207, 225, 243)
STAGES = {1: "SO'ZLAR", 2: "SO'ZLAR", 3: "SO'ZLAR", 4: "SO'ZLAR", 5: "O'QISH", 6: "O'QISH",
          7: "GRAMMATIKA", 8: "MAQOL"}


def vfont(name: str, size: int, weight: int | None = None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def sky_bg(w: int, h: int) -> Image.Image:
    g = Image.new("RGB", (1, 2))
    g.putpixel((0, 0), SKY1)
    g.putpixel((0, 1), SKY2)
    return g.resize((w, h), Image.BILINEAR)


def quiz_card(n: int, total: int, title: str, emoji: str | None, big_text: str | None):
    """Test kartochkasi: yumshoq havorang fon, oq karta, to'q ko'k matn, oltin bezak."""
    w, h = 1280, 720
    img = sky_bg(w, h)
    # karta soyasi va o'zi
    from PIL import ImageFilter
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).rounded_rectangle([70, 78, w - 70, h - 50], radius=40, fill=90)
    img.paste((120, 150, 190), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([60, 60, w - 60, h - 60], radius=40, fill=(255, 255, 255))
    # raqam
    f = vfont("Montserrat[wght].ttf", 30, 700)
    t = f"{n} / {total}"
    tw = d.textlength(t, font=f)
    d.rounded_rectangle([100, 96, 100 + tw + 56, 152], radius=28, fill=NAVY)
    d.text((128, 106), t, font=f, fill=(255, 255, 255))
    # bosqich nomi (oltin)
    stage = STAGES.get(n, "")
    fs = vfont("Montserrat[wght].ttf", 22, 600)
    sx = w - 100 - sum(d.textlength(c, font=fs) + 4 for c in stage)
    for c in stage:
        d.text((sx, 112), c, font=fs, fill=GOLD_D)
        sx += d.textlength(c, font=fs) + 4
    # yo'l: nuqtalar (o'tilgan — to'q ko'k, hozirgi — oltin, keyingilar — bo'sh)
    gap, r = 46, 11
    x0 = (w - gap * (total - 1)) / 2
    d.line([x0, 124, x0 + gap * (total - 1), 124], fill=(210, 222, 238), width=4)
    for i in range(1, total + 1):
        cx = x0 + gap * (i - 1)
        if i < n:
            d.ellipse([cx - r, 124 - r, cx + r, 124 + r], fill=NAVY)
        elif i == n:
            star(d, cx, 124, 20, (214, 170, 80))
        else:
            d.ellipse([cx - r, 124 - r, cx + r, 124 + r], fill=(255, 255, 255), outline=(170, 190, 215), width=3)
    # markaziy rasm yoki matn
    if emoji:
        if len(emoji) > 1:  # bir nechta emoji yonma-yon
            parts = [emoji_img(c, 150) for c in emoji]
            total_w = sum(p.width for p in parts) + 40 * (len(parts) - 1)
            x = (w - total_w) // 2
            for p in parts:
                img.paste(p, (x, 230 + (160 - p.height) // 2), p)
                x += p.width + 40
        else:
            e = emoji_img(emoji, 250)
            img.paste(e, ((w - e.width) // 2, 185), e)
    if big_text:
        size = 92 if len(big_text) <= 4 else 64
        while size > 30 and d.textlength(big_text, font=vfont("PlayfairDisplay[wght].ttf", size, 700)) > w - 260:
            size -= 2
        fb = vfont("PlayfairDisplay[wght].ttf", size, 700)
        tb = d.textbbox((0, 0), big_text, font=fb)
        bx, by = (w - (tb[2] - tb[0])) / 2, 300 - (tb[3] - tb[1]) / 2
        if len(big_text) <= 4:  # bitta so'z — ramkada
            d.rounded_rectangle([bx - 50, by - 30, bx + tb[2] - tb[0] + 50, by + tb[3] - tb[1] + 50], radius=26,
                                fill=(238, 245, 252), outline=(201, 219, 238), width=3)
        d.text((bx - tb[0], by - tb[1]), big_text, font=fb, fill=NAVY)
    # savol
    ft = vfont("PlayfairDisplay[wght].ttf", 60, 700)
    center(d, 498, title, ft, NAVY, w)
    d.line([w / 2 - 110, 590, w / 2 - 14, 590], fill=GOLD_D, width=3)
    d.line([w / 2 + 14, 590, w / 2 + 110, 590], fill=GOLD_D, width=3)
    star(d, w / 2, 590, 9, GOLD_D)
    img.save(OUT / f"quiz{n}.jpg", quality=88)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from bot.quiz import QUESTIONS

    OUT.mkdir(exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "quiz":  # faqat test rasmlari:  python tools/make_images.py quiz
        for i, q in enumerate(QUESTIONS, 1):
            quiz_card(i, len(QUESTIONS), q.card_title, q.card_emoji, q.card_text)
        sys.exit(print("Test rasmlari tayyor"))
    style = sys.argv[1].upper() if len(sys.argv) > 1 else WELCOME_STYLE
    if style == "A":
        import welcome_saroy
        welcome_saroy.FD = str(Path(__file__).resolve().parent / "fonts") + "/"
        welcome_saroy.make(str(OUT / "welcome.jpg"))
    else:
        from welcome_designs import design_b, design_c
        {"B": design_b, "C": design_c}[style]().save(OUT / "welcome.jpg", quality=90)
    avatar()
    for i, q in enumerate(QUESTIONS, 1):
        quiz_card(i, len(QUESTIONS), q.card_title, q.card_emoji, q.card_text)
    print("Tayyor:", sorted(p.name for p in OUT.iterdir()))

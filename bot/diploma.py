"""Daraja testidan keyin bolaga shaxsiy diplom rasmi (ismi, yulduzlari va tavsiya bilan)."""
import io
import math
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools" / "fonts"
PORTRAIT = ROOT / "assets" / "navoi_portrait.png"
W, H = 1280, 900
NAVY = (28, 51, 96)
INK2 = (58, 80, 114)
GOLD = (176, 132, 52)
GOLD_L = (222, 186, 110)
SKY1, SKY2 = (244, 249, 254), (207, 225, 243)

TEXT = {
    "uz": dict(title="D I P L O M", bravo="Barakalla", sub="O'zbek tili daraja testini topshirdi",
               rec="Tavsiya", center="Alisher Navoiy nomidagi ta'lim va madaniyat markazi · Berlin"),
    "ru": dict(title="Д И П Л О М", bravo="Молодец", sub="прошёл(ла) тест на уровень узбекского языка",
               rec="Рекомендуем", center="Центр образования и культуры имени Алишера Навои · Берлин"),
    "de": dict(title="U R K U N D E", bravo="Super gemacht", sub="hat den Usbekisch-Niveautest geschafft",
               rec="Empfehlung", center="Alisher-Navoi-Zentrum für Bildung und Kultur · Berlin"),
}


def _font(name: str, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def _fit(d: ImageDraw.ImageDraw, text: str, name: str, size: int, weight: int, max_w: int):
    while size > 24:
        f = _font(name, size, weight)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return _font(name, size, weight)


def _star(cx, cy, r, inner=0.45, n=5):
    return [(cx + (r if i % 2 == 0 else r * inner) * math.cos(math.pi / n * i - math.pi / 2),
             cy + (r if i % 2 == 0 else r * inner) * math.sin(math.pi / n * i - math.pi / 2)) for i in range(2 * n)]


def _girih(cx, cy, r):
    return [(cx + (r if i % 2 == 0 else r * 0.55) * math.cos(math.pi / 8 * i - math.pi / 2),
             cy + (r if i % 2 == 0 else r * 0.55) * math.sin(math.pi / 8 * i - math.pi / 2)) for i in range(16)]


def _center(d, y, text, font, fill):
    d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)


@lru_cache(maxsize=1)
def _base() -> Image.Image:
    """Ism va natijasiz asos (bir marta chiziladi)."""
    g = Image.new("RGB", (1, 2))
    g.putpixel((0, 0), SKY1)
    g.putpixel((0, 1), SKY2)
    img = g.resize((W, H), Image.BILINEAR)
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle([58, 66, W - 58, H - 42], radius=34, fill=90)
    img.paste((120, 150, 190), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([50, 50, W - 50, H - 50], radius=34, fill=(255, 255, 255))
    d.rounded_rectangle([74, 74, W - 74, H - 74], radius=24, outline=GOLD, width=3)
    d.rounded_rectangle([84, 84, W - 84, H - 84], radius=18, outline=GOLD_L, width=1)
    for cx, cy in [(74, 74), (W - 74, 74), (74, H - 74), (W - 74, H - 74)]:
        d.polygon(_girih(cx, cy, 22), fill=GOLD)
        d.polygon(_girih(cx, cy, 9), fill=(255, 255, 255))
    # portret (doira, oltin halqa)
    if PORTRAIT.exists():
        p = ImageOps.fit(Image.open(PORTRAIT).convert("RGB"), (150, 150), centering=(0.5, 0.25))
        mask = Image.new("L", (150, 150), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 149, 149], fill=255)
        cx = W // 2
        d.ellipse([cx - 84, 100, cx + 84, 268], fill=GOLD)
        d.ellipse([cx - 79, 105, cx + 79, 263], fill=(255, 255, 255))
        img.paste(p, (cx - 75, 109), mask)
    return img


def render(name: str, score: int, total: int, group: str, lang: str) -> bytes:
    tx = TEXT.get(lang, TEXT["uz"])
    img = _base().copy()
    d = ImageDraw.Draw(img)
    _center(d, 292, tx["title"], _font("Montserrat[wght].ttf", 26, 700), GOLD)
    name = " ".join(name.split())[:28]
    hello = f"{tx['bravo']}, {name}!" if name else f"{tx['bravo']}!"
    _center(d, 336, hello, _fit(d, hello, "PlayfairDisplay[wght].ttf", 76, 700, W - 260), NAVY)
    _center(d, 446, tx["sub"], _font("CormorantGaramond[wght].ttf", 36, 600), INK2)
    # yulduzlar
    r, gap = 30, 76
    x0 = (W - gap * (total - 1)) / 2
    for i in range(total):
        pts = _star(x0 + gap * i, 548, r)
        if i < score:
            d.polygon(pts, fill=(236, 178, 46), outline=GOLD)
        else:
            d.polygon(pts, fill=(236, 242, 249), outline=(176, 194, 218))
    _center(d, 590, f"{score} / {total}", _font("Montserrat[wght].ttf", 28, 700), NAVY)
    # tavsiya
    f = _font("Montserrat[wght].ttf", 30, 600)
    label = f"{tx['rec']}: {group}"
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 36, 650, (W + tw) / 2 + 36, 712], radius=31, fill=NAVY)
    _center(d, 662, label, f, (255, 255, 255))
    foot = f"{tx['center']} · {datetime.now():%d.%m.%Y}"
    _center(d, 760, foot, _fit(d, foot, "Montserrat[wght].ttf", 20, 500, W - 240), (108, 126, 150))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    return buf.getvalue()

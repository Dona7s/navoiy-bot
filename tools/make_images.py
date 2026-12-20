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


def welcome():
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), LAPIS)
    d = ImageDraw.Draw(img)
    # yumshoq markaziy nur
    for r in range(420, 0, -6):
        t = r / 420
        col = tuple(int(LAPIS[i] * t + (40, 80, 150)[i] * (1 - t)) for i in range(3))
        d.ellipse([w / 2 - r * 1.5, h / 2 - r, w / 2 + r * 1.5, h / 2 + r], fill=col)
    tile_border(img)
    d = ImageDraw.Draw(img)
    star(d, w / 2, 150, 46, GOLD)
    star(d, w / 2, 150, 24, LAPIS)
    center(d, 215, "NAVOI ZENTRUM BERLIN", ImageFont.truetype(SERIF_B, 64), CREAM, w)
    center(d, 298, "Alisher Navoiy nomidagi ta'lim va madaniyat markazi", ImageFont.truetype(SERIF, 34), GOLD, w)
    d.line([w / 2 - 230, 360, w / 2 + 230, 360], fill=GOLD, width=2)
    qf = ImageFont.truetype(SERIF_I, 40)
    center(d, 388, "«Odamiy ersang demagil odami,", qf, CREAM, w)
    center(d, 438, "Onikim yo'q xalq g'amidin g'ami»", qf, CREAM, w)
    center(d, 496, "— Alisher Navoiy", ImageFont.truetype(SERIF, 30), GOLD, w)
    center(d, 578, "O'zbek tili  •  Adabiyot  •  Madaniyat  •  6–15 yosh", ImageFont.truetype(SANS, 28), (200, 220, 240), w)
    img.save(OUT / "welcome.jpg", quality=90)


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


def quiz_card(n: int, total: int, title: str, emoji: str | None, big_text: str | None):
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), CREAM)
    tile_border(img, band=40)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 80, 290, 140], radius=30, fill=LAPIS)
    center_x = 190
    f = ImageFont.truetype(SANS_B, 32)
    t = f"{n} / {total}"
    d.text((center_x - d.textlength(t, font=f) / 2, 92), t, font=f, fill=CREAM)
    if emoji:
        e = emoji_img(emoji, 300 if len(emoji) == 1 else 200)
        if len(emoji) > 1:  # bir nechta emoji yonma-yon
            parts = [emoji_img(c, 170) for c in emoji]
            total_w = sum(p.width for p in parts) + 40 * (len(parts) - 1)
            x = (w - total_w) // 2
            for p in parts:
                img.paste(p, (x, 170 + (200 - p.height) // 2), p)
                x += p.width + 40
        else:
            img.paste(e, ((w - e.width) // 2, 140), e)
    if big_text:
        size = 66
        while size > 30 and d.textlength(big_text, font=ImageFont.truetype(SERIF_B, size)) > w - 220:
            size -= 2
        center(d, 300 - size // 2, big_text, ImageFont.truetype(SERIF_B, size), LAPIS, w)
    center(d, 520, title, ImageFont.truetype(SERIF_B, 58), LAPIS_D, w)
    img.save(OUT / f"quiz{n}.jpg", quality=88)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT))
    from bot.quiz import QUESTIONS

    OUT.mkdir(exist_ok=True)
    welcome()
    avatar()
    for i, q in enumerate(QUESTIONS, 1):
        quiz_card(i, len(QUESTIONS), q.card_title, q.card_emoji, q.card_text)
    print("Tayyor:", sorted(p.name for p in OUT.iterdir()))

"""Kirish rasmi: "Saroy" uslubi + Navoiy portreti (oltin ravoq ichida).

Ishlatish:  python tools/welcome_portrait.py PORTRET.jpg assets/welcome.jpg [lapis|zumrad|bordo|ivory|osmon|firuza|firuza_oq|bayroq|havo]
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

import welcome_saroy as ws

ws.FD = str(Path(__file__).resolve().parent / "fonts") + "/"
S, W, H = ws.S, ws.W, ws.H


def arch_points(x0, x1, ytop, yspring, ybot, steps=40):
    """Ikki markazli o'tkir ravoq (peshtoq) shakli."""
    cx = (x0 + x1) / 2
    pts = [(x0, ybot), (x0, yspring)]
    for i in range(1, steps + 1):
        t = i / steps
        c = (x0, ytop + (yspring - ytop) * 0.18)
        pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * c[0] + t * t * cx,
                    (1 - t) ** 2 * yspring + 2 * (1 - t) * t * c[1] + t * t * ytop))
    for i in range(1, steps + 1):
        t = i / steps
        c = (x1, ytop + (yspring - ytop) * 0.18)
        pts.append(((1 - t) ** 2 * cx + 2 * (1 - t) * t * c[0] + t * t * x1,
                    (1 - t) ** 2 * ytop + 2 * (1 - t) * t * c[1] + t * t * yspring))
    pts.append((x1, ybot))
    return pts


def make(portrait_path: str | None, out: str) -> None:
    img = ws.background()
    if ws.P.get("flag"):
        flag_ribbons(img)
    ws.frame(img)
    # --- ravoq (portret oynasi) ---
    ax0, ax1 = 120 * S, 470 * S
    ytop, yspring, ybot = 100 * S, 270 * S, 640 * S
    outer = arch_points(ax0 - 22 * S, ax1 + 22 * S, ytop - 28 * S, yspring, ybot + 22 * S)
    inner = arch_points(ax0, ax1, ytop, yspring, ybot)
    # soya va to'q fon
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).polygon(outer, fill=200)
    img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 18 * S), sh.filter(ImageFilter.GaussianBlur(22 * S)))
    ImageDraw.Draw(img).polygon(outer, fill=ws.DEEP)
    # naqshli lenta (ravoq atrofida yulduzlar)
    band = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(band)
    mid = arch_points(ax0 - 11 * S, ax1 + 11 * S, ytop - 14 * S, yspring, ybot + 11 * S, steps=60)
    dist, k = 0.0, 0
    for (x1, y1), (x2, y2) in zip(mid, mid[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        while dist <= seg:
            t = dist / seg if seg else 0
            r = 6 * S if k % 2 == 0 else 3 * S
            bd.polygon(ws.star(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, 0.5), fill=255)
            dist += 15 * S
            k += 1
        dist -= seg
    if ws.P.get("flag"):  # bayroqdagidek oq yulduzlar
        img.paste(Image.new("RGB", (W, H), (255, 255, 255)), (0, 0), band)
    else:
        ws.paste_gold(img, band, glow=False)
    # portret
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(inner, fill=255)
    bw, bh = int(ax1 - ax0), int(ybot - ytop)
    if portrait_path:
        p = Image.open(portrait_path).convert("RGB")
        p = ImageOps.fit(p, (bw, bh), Image.LANCZOS, centering=(0.5, 0.3))
    else:  # namuna (portret yuborilguncha)
        p = Image.new("RGB", (bw, bh), (196, 170, 120))
        pd = ImageDraw.Draw(p)
        pd.ellipse([bw * 0.3, bh * 0.18, bw * 0.7, bh * 0.48], fill=(150, 120, 80))
        pd.ellipse([bw * 0.15, bh * 0.5, bw * 0.85, bh * 1.2], fill=(150, 120, 80))
    layer = Image.new("RGB", (W, H))
    layer.paste(p, (int(ax0), int(ytop)))
    img.paste(layer, (0, 0), mask)
    # ichki yumshoq qorayish (chuqurlik)
    vin = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vin).polygon(inner, fill=255)
    edge = ImageChopsDiff(vin)
    img.paste(Image.new("RGB", (W, H), (5, 12, 30)), (0, 0), edge)
    # oltin chiziqlar
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    md.line(inner + [inner[0]], fill=255, width=4 * S, joint="curve")
    md.line(outer + [outer[0]], fill=255, width=3 * S, joint="curve")
    cx = (ax0 + ax1) / 2
    md.polygon(ws.star(cx, ytop - 28 * S, 13 * S, 0.5), fill=255)
    ws.paste_gold(img, m)
    # --- matn (o'ng tomon) ---
    ws.right_text(img, int(560 * S))
    img.resize((1280, 720), Image.LANCZOS).save(out, quality=93)


FLAG = [((0, 153, 181), 9), ((206, 17, 38), 2), ((255, 255, 255), 4), ((206, 17, 38), 2), ((30, 181, 58), 9)]


def flag_ribbons(img):
    """Yuqori va pastki chetda O'zbekiston bayrog'i ranglaridagi lenta."""
    d = ImageDraw.Draw(img)
    total = sum(h for _, h in FLAG) * S
    for y0 in (0, H - total):
        y = y0
        for color, h in FLAG:
            d.rectangle([0, y, W, y + h * S], fill=color)
            y += h * S


def ImageChopsDiff(mask):
    """Maska chetlari bo'ylab ichkariga yumshoq soya."""
    blurred = mask.filter(ImageFilter.GaussianBlur(28 * S))
    from PIL import ImageChops
    return ImageChops.subtract(mask, blurred).point(lambda v: int(min(255, v * 1.6)))


if __name__ == "__main__":
    if len(sys.argv) > 3:
        ws.use_palette(sys.argv[3])
    make(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "-" else None,
         sys.argv[2] if len(sys.argv) > 2 else "welcome_portrait.jpg")
    print("ok")

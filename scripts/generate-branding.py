#!/usr/bin/env python3
"""Gera icones adaptativos e splash screens do NEON//STACK a partir da identidade do jogo."""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "android", "app", "src", "main", "res")
STORE = os.path.join(ROOT, "assets", "store")
BRANDING = os.path.join(ROOT, "assets", "branding")

FONT_BOLD = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = "/system/fonts/DroidSans-Bold.ttf"

INK = (8, 11, 22, 255)
CYAN = (88, 246, 255, 255)
PINK = (255, 61, 168, 255)
AMBER = (255, 184, 77, 255)
DARK_BLOCK = (15, 30, 46, 255)

SS = 4  # supersampling


def font(size):
    try:
        return ImageFont.truetype(FONT_BOLD, size)
    except Exception:
        return ImageFont.load_default()


def vertical_gradient(size, top, bottom):
    w, h = size
    img = Image.new("RGBA", (1, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        d.point((0, y), (
            int(top[0] + (bottom[0] - top[0]) * t),
            int(top[1] + (bottom[1] - top[1]) * t),
            int(top[2] + (bottom[2] - top[2]) * t),
            255,
        ))
    return img.resize((w, h), Image.BILINEAR)


def radial_glow(size, center, radius, color, strength=120):
    w, h = size
    small = (max(8, w // 8), max(8, h // 8))
    layer = Image.new("RGBA", small, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = center[0] / w * small[0], center[1] / h * small[1]
    r = radius / w * small[0]
    steps = 24
    for i in range(steps, 0, -1):
        t = i / steps
        rr = r * t
        a = int(strength * (1 - t) ** 1.8)
        d.ellipse([cx - rr, cy - rr * (h / w), cx + rr, cy + rr * (h / w)], fill=color[:3] + (a,))
    return layer.resize((w, h), Image.BICUBIC)


def rounded_mask(size, radius):
    m = Image.new("L", (size[0] * SS, size[1] * SS), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, m.width - 1, m.height - 1], radius=radius * SS, fill=255)
    return m.resize(size, Image.LANCZOS)


def circle_mask(size):
    m = Image.new("L", (size[0] * SS, size[1] * SS), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([0, 0, m.width - 1, m.height - 1], fill=255)
    return m.resize(size, Image.LANCZOS)


def draw_logo_blocks(img, cx, cy, unit, glow=True, alpha=255):
    """Desenha a torre de blocos neon. unit ~ largura do bloco de baixo."""
    w, h = img.size
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bh = unit * 0.22
    gap = unit * 0.055
    rows = [
        (unit, 0.0, CYAN),
        (unit * 0.78, 1.0, PINK),
        (unit * 0.56, 2.0, CYAN),
    ]
    for width, idx, color in rows:
        y = cy + (unit * 0.34) - idx * (bh + gap) - bh
        x = cx - width / 2
        r = max(2, int(bh * 0.22))
        d.rounded_rectangle([x, y, x + width, y + bh], radius=r, fill=DARK_BLOCK, outline=color, width=max(2, int(unit * 0.022)))
        inner = max(2, int(unit * 0.014))
        d.rounded_rectangle(
            [x + inner * 2, y + inner * 2, x + width - inner * 2, y + bh - inner * 2],
            radius=max(1, r - inner),
            outline=color[:3] + (110,),
            width=max(1, int(unit * 0.008)),
        )
        shine = int(bh * 0.28)
        d.line([(x + r, y + shine), (x + width - r, y + shine)], fill=(255, 255, 255, 90), width=max(1, int(unit * 0.008)))
    # antena / farol no topo
    top_y = cy + (unit * 0.34) - 2 * (bh + gap) - bh
    dot_r = max(2.0, unit * 0.055)
    d.ellipse([cx - dot_r, top_y - gap - dot_r * 2, cx + dot_r, top_y - gap], fill=PINK)
    d.line([(cx, top_y - gap - dot_r * 2), (cx, top_y)], fill=PINK[:3] + (150,), width=max(1, int(unit * 0.012)))

    if glow:
        blurred = layer.filter(ImageFilter.GaussianBlur(max(1, unit * 0.045)))
        img.alpha_composite(blurred)
    if alpha < 255:
        a = layer.getchannel("A").point(lambda v: int(v * alpha / 255))
        layer.putalpha(a)
    img.alpha_composite(layer)


def skyline(draw, w, h, scale, color=(5, 9, 18, 255)):
    rnd = random.Random(419419)
    base = h
    x = -10
    while x < w + 10:
        bw = rnd.randint(int(18 * scale), int(52 * scale))
        bh = rnd.randint(int(28 * scale), int(120 * scale))
        draw.rectangle([x, base - bh, x + bw, base], fill=color)
        if rnd.random() < 0.75:
            for wy in range(int(base - bh + 8 * scale), int(base - 6 * scale), max(4, int(11 * scale))):
                for wx in range(int(x + 5 * scale), int(x + bw - 5 * scale), max(5, int(12 * scale))):
                    if rnd.random() < 0.5:
                        c = CYAN if rnd.random() < 0.7 else PINK
                        draw.rectangle([wx, wy, wx + max(1, int(2 * scale)), wy + max(1, int(3 * scale))], fill=c[:3] + (rnd.randint(40, 130),))
        x += bw + rnd.randint(int(3 * scale), int(9 * scale))


def make_icon_master(size=1024, shape="square"):
    img = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    bg = vertical_gradient((size * SS, size * SS), (13, 19, 40), (5, 8, 17))
    bg.alpha_composite(radial_glow((size * SS, size * SS), (size * SS * 0.5, size * SS * 0.62), size * SS * 0.52, CYAN, 70))
    bg.alpha_composite(radial_glow((size * SS, size * SS), (size * SS * 0.18, size * SS * 0.14), size * SS * 0.42, PINK, 48))
    # grade sutil
    gd = ImageDraw.Draw(bg)
    step = int(size * SS / 13)
    for i in range(1, 13):
        gd.line([(i * step, 0), (i * step, size * SS)], fill=(88, 246, 255, 12), width=max(1, SS))
        gd.line([(0, i * step), (size * SS, i * step)], fill=(88, 246, 255, 12), width=max(1, SS))
    img.alpha_composite(bg)
    draw_logo_blocks(img, size * SS * 0.5, size * SS * 0.5, size * SS * 0.40)
    # vinyeta
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-size * SS * 0.2, -size * SS * 0.2, size * SS * 1.2, size * SS * 1.2], outline=(0, 0, 0, 80), width=int(size * SS * 0.2))
    img.alpha_composite(vig)
    out = img.resize((size, size), Image.LANCZOS)
    if shape == "round":
        out.putalpha(circle_mask((size, size)))
    elif shape == "rounded":
        out.putalpha(rounded_mask((size, size), int(size * 0.22)))
    return out


def make_foreground(size):
    img = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    draw_logo_blocks(img, size * SS * 0.5, size * SS * 0.52, size * SS * 0.42)
    return img.resize((size, size), Image.LANCZOS)


def wrap_text(draw, text, fnt, max_width):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= max_width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_splash(w, h):
    img = vertical_gradient((w, h), (8, 11, 25), (6, 9, 18))
    img.alpha_composite(radial_glow((w, h), (w * 0.5, h * 0.52), min(w, h) * 0.62, CYAN, 52))
    img.alpha_composite(radial_glow((w, h), (w * 0.12, h * 0.12), min(w, h) * 0.5, PINK, 40))
    d = ImageDraw.Draw(img)
    skyline(d, w, h, max(0.6, min(w, h) / 600), (4, 7, 14, 255))

    scale = min(w / 480.0, h / 800.0)
    scale = max(0.55, min(scale, 2.4))
    logo_unit = min(w, h) * 0.30
    logo_cy = h * 0.42
    draw_logo_blocks(img, w * 0.5, logo_cy, logo_unit)

    title_size = max(22, int(min(w, h) * 0.095))
    sub_size = max(9, int(min(w, h) * 0.030))
    title = font(title_size)
    sub = font(sub_size)
    title_text = "NEON//STACK"
    sub_text = "T O R R E   D E   M E G A C I D A D E"
    ty = logo_cy + logo_unit * 0.78
    tw = d.textlength(title_text, font=title)
    # brilho do titulo
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.text(((w - tw) / 2, ty), title_text, font=title, fill=CYAN)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(max(2, title_size * 0.16))))
    d.text(((w - tw) / 2, ty), title_text, font=title, fill=(244, 252, 255, 255))
    sw = d.textlength(sub_text, font=sub)
    d.text(((w - sw) / 2, ty + title_size * 1.18), sub_text, font=sub, fill=CYAN[:3] + (210,))
    foot_size = max(7, int(min(w, h) * 0.018))
    foot = font(foot_size)
    foot_text = "CRIADO POR IVAN MOREIRA DE ARAUJO"
    fw = d.textlength(foot_text, font=foot)
    if h > w:  # retrato
        d.text(((w - fw) / 2, h - foot_size * 3.4), foot_text, font=foot, fill=(190, 218, 232, 120))
    return img.convert("RGB")


def save(img, *parts):
    path = os.path.join(RES, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, "PNG", optimize=True)
    print("gerado:", os.path.relpath(path, ROOT))


def main():
    os.makedirs(STORE, exist_ok=True)
    os.makedirs(BRANDING, exist_ok=True)

    # Icones legados (inclui fundo) e redondos.
    densities = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    for density, size in densities.items():
        rounded = make_icon_master(size, "rounded")
        round_icon = make_icon_master(size, "round")
        save(rounded, "mipmap-" + density, "ic_launcher.png")
        save(round_icon, "mipmap-" + density, "ic_launcher_round.png")
    # Recursos adaptativos: foreground PNG em todas as densidades.
    for density, size in densities.items():
        save(make_foreground(size * 108 // 48), "mipmap-" + density, "ic_launcher_foreground.png")

    # Splash screens.
    splash_sizes = {
        "drawable": (480, 320),
        "drawable-land-mdpi": (480, 320),
        "drawable-land-hdpi": (800, 480),
        "drawable-land-xhdpi": (1280, 720),
        "drawable-land-xxhdpi": (1600, 960),
        "drawable-land-xxxhdpi": (1920, 1280),
        "drawable-port-mdpi": (320, 480),
        "drawable-port-hdpi": (480, 800),
        "drawable-port-xhdpi": (720, 1280),
        "drawable-port-xxhdpi": (960, 1600),
        "drawable-port-xxxhdpi": (1280, 1920),
    }
    for folder, (w, h) in splash_sizes.items():
        save(make_splash(w, h), folder, "splash.png")

    # Arte para a ficha da Play Store.
    icon_store = make_icon_master(512, "square").convert("RGB")
    icon_store.save(os.path.join(STORE, "icon-512.png"), "PNG", optimize=True)
    print("gerado: assets/store/icon-512.png")

    feature = make_splash(1024, 500)
    feature.save(os.path.join(STORE, "feature-graphic-1024x500.png"), "PNG", optimize=True)
    print("gerado: assets/store/feature-graphic-1024x500.png")

    make_icon_master(1024, "square").save(os.path.join(BRANDING, "icon-master-1024.png"), "PNG", optimize=True)
    print("gerado: assets/branding/icon-master-1024.png")


if __name__ == "__main__":
    main()

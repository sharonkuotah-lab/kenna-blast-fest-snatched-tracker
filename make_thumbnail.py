#!/usr/bin/env python3
"""Creates a pink 'weekly vlog' YouTube thumbnail with digital makeup."""

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps
import numpy as np
import os, math

BASE = "/root/.claude/uploads/85a22bba-b609-5f60-90bd-1f50002f5eba/"
OUT  = "/home/user/kenna-blast-fest-snatched-tracker/thumbnail_pink.jpg"

W, H = 1280, 720  # YouTube thumbnail

# palette
HOT_PINK   = (255,  20, 147)
DEEP_PINK  = (200,  10, 100)
LIGHT_PINK = (255, 182, 193)
MAUVE      = (180,  50, 110)
WHITE      = (255, 255, 255)
CREAM      = (255, 245, 235)
DARK_BG    = ( 55,   8,  32)
MID_BG     = ( 90,  15,  55)

SERIF_BOLD = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
SERIF_ITAL = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"
SANS_BOLD  = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_REG   = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def load_fixed(path):
    img = Image.open(path)
    return ImageOps.exif_transpose(img).convert("RGB")


# ──────────────────────────────────────────────────────────────────────────────
# Digital makeup
# Based on observed portrait: 2316x2470 (after 80% crop)
# Face landmark estimates (as fraction of image after crop):
#   forehead top:  y≈0.15
#   eyes:          y≈0.34-0.40  left_eye x≈0.35  right_eye x≈0.56
#   cheeks:        y≈0.47-0.56  left x≈0.22       right x≈0.56
#   nose tip:      x≈0.42 y≈0.52
#   lips:          y≈0.60-0.67  x≈0.42
# ──────────────────────────────────────────────────────────────────────────────

def apply_makeup(img: Image.Image) -> Image.Image:
    img = img.copy()
    w, h = img.size
    acc = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def soft_ellipse(layer, cx, cy, rx, ry, color, blur):
        buf = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(buf).ellipse(
            [cx - rx, cy - ry, cx + rx, cy + ry], fill=color)
        buf = buf.filter(ImageFilter.GaussianBlur(radius=blur))
        return Image.alpha_composite(layer, buf)

    # ── blush (both cheeks) ──────────────────────────────────────────────────
    for (bx, by) in [(0.22, 0.52), (0.57, 0.50)]:
        acc = soft_ellipse(acc,
            int(w * bx), int(h * by),
            int(w * 0.12), int(h * 0.08),
            (245, 55, 115, 120), blur=int(w * 0.05))

    # extra glow on cheekbones (lighter highlight blush)
    for (bx, by) in [(0.25, 0.47), (0.55, 0.46)]:
        acc = soft_ellipse(acc,
            int(w * bx), int(h * by),
            int(w * 0.07), int(h * 0.04),
            (255, 170, 205, 75), blur=int(w * 0.03))

    # ── eyeshadow / smoky lid (bold mauve-pink) ──────────────────────────────
    for (ex, ey) in [(0.35, 0.37), (0.56, 0.36)]:
        # deep base shadow
        acc = soft_ellipse(acc,
            int(w * ex), int(h * (ey + 0.018)),
            int(w * 0.09), int(h * 0.05),
            (110, 10, 65, 160), blur=int(w * 0.028))
        # mid pink lid
        acc = soft_ellipse(acc,
            int(w * ex), int(h * (ey + 0.008)),
            int(w * 0.075), int(h * 0.038),
            (190, 40, 110, 110), blur=int(w * 0.020))
        # inner corner highlight sparkle
        acc = soft_ellipse(acc,
            int(w * ex), int(h * ey),
            int(w * 0.022), int(h * 0.013),
            (255, 190, 220, 100), blur=int(w * 0.010))

    # ── lower lash line (dark liner, more opaque) ───────────────────────────
    liner = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(liner)
    for (ex, ey) in [(0.35, 0.395), (0.56, 0.385)]:
        cx, cy = int(w * ex), int(h * ey)
        erx, ery = int(w * 0.075), int(h * 0.016)
        ld.ellipse([cx - erx, cy - ery, cx + erx, cy + ery],
                   fill=(40, 2, 28, 150))
    liner = liner.filter(ImageFilter.GaussianBlur(radius=int(w * 0.009)))
    acc = Image.alpha_composite(acc, liner)

    # ── lip tint (vivid hot pink) ─────────────────────────────────────────────
    # dark base layer
    acc = soft_ellipse(acc,
        int(w * 0.42), int(h * 0.625),
        int(w * 0.095), int(h * 0.038),
        (180, 15, 85, 180), blur=int(w * 0.016))
    # bright pink overlay
    acc = soft_ellipse(acc,
        int(w * 0.42), int(h * 0.622),
        int(w * 0.085), int(h * 0.032),
        (240, 50, 130, 130), blur=int(w * 0.012))
    # Lip gloss highlight strip
    acc = soft_ellipse(acc,
        int(w * 0.415), int(h * 0.618),
        int(w * 0.045), int(h * 0.013),
        (255, 210, 230, 115), blur=int(w * 0.007))

    # ── nose highlight strip ─────────────────────────────────────────────────
    acc = soft_ellipse(acc,
        int(w * 0.42), int(h * 0.47),
        int(w * 0.018), int(h * 0.07),
        (255, 240, 245, 55), blur=int(w * 0.012))

    # ── forehead subtle glow ─────────────────────────────────────────────────
    acc = soft_ellipse(acc,
        int(w * 0.42), int(h * 0.26),
        int(w * 0.12), int(h * 0.06),
        (255, 220, 235, 30), blur=int(w * 0.04))

    # composite
    base_rgba = img.convert("RGBA")
    result = Image.alpha_composite(base_rgba, acc).convert("RGB")
    result = ImageEnhance.Color(result).enhance(1.20)
    result = ImageEnhance.Contrast(result).enhance(1.06)
    result = ImageEnhance.Brightness(result).enhance(1.04)
    return result


def circle_crop(img: Image.Image, size: int) -> Image.Image:
    img = img.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size, size], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, mask=mask)
    return out


def draw_arc_text(canvas, text, cx, cy, radius, font_size=17,
                  start_deg=190, end_deg=350, color=WHITE):
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype(SANS_BOLD, font_size)
    except Exception:
        font = ImageFont.load_default()
    chars = list(text)
    n = len(chars)
    a0 = math.radians(start_deg)
    a1 = math.radians(end_deg)
    step = (a1 - a0) / max(n - 1, 1)
    for i, ch in enumerate(chars):
        angle = a0 + i * step
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        bb = font.getbbox(ch)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((x - tw / 2, y - th / 2), ch, font=font, fill=color)


def grad_bg(w, h):
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for y in range(h):
        t = y / h
        for c, (a, b) in enumerate(zip(DARK_BG, MID_BG)):
            arr[y, :, c] = a * (1 - t) + b * t
    # subtle left-edge warm blush
    for x in range(w):
        s = max(0.0, 1 - x / (w * 0.55))
        arr[:, x, 0] = np.clip(arr[:, x, 0] + s * 60, 0, 255)
        arr[:, x, 2] = np.clip(arr[:, x, 2] + s * 10, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def alpha_paste(canvas, layer, pos=(0, 0)):
    c = canvas.convert("RGBA")
    c.paste(layer, pos, layer)
    return c.convert("RGB")


def outlined(draw, pos, text, font, fill, stroke, sw=3):
    x, y = pos
    for dx in range(-sw, sw + 1):
        for dy in range(-sw, sw + 1):
            if dx or dy:
                draw.text((x + dx, y + dy), text, font=font, fill=stroke)
    draw.text(pos, text, font=font, fill=fill)


# ── right-side accent: glitchy stacked photo strips ──────────────────────────
def build_right_panel(img2: Image.Image, panel_w: int, panel_h: int) -> Image.Image:
    """Stack tinted photo strips + decorative text for the right side."""
    panel = Image.new("RGB", (panel_w, panel_h), DARK_BG)
    draw  = ImageDraw.Draw(panel)

    iw, ih = img2.size
    # portrait crop of img2
    sq = min(iw, ih)
    face_crop = img2.crop(((iw - sq) // 2, (ih - sq) // 2,
                            (iw + sq) // 2, (ih + sq) // 2))

    # top photo strip
    strip1 = face_crop.resize((panel_w, panel_w), Image.LANCZOS)
    # pink duotone
    tint1 = Image.new("RGB", strip1.size, (220, 30, 110))
    strip1 = Image.blend(strip1, tint1, 0.30)
    panel.paste(strip1, (0, 10))

    # thin separator bar
    draw.rectangle([0, panel_w + 10, panel_w, panel_w + 18], fill=HOT_PINK)

    # bottom strip (different tint)
    strip2 = face_crop.crop((0, sq // 4, sq, sq * 3 // 4))
    strip2 = strip2.resize((panel_w, int(panel_h * 0.28)), Image.LANCZOS)
    tint2 = Image.new("RGB", strip2.size, (255, 130, 180))
    strip2 = Image.blend(strip2, tint2, 0.40)
    panel.paste(strip2, (0, panel_w + 22))

    # "pink era" label
    try:
        lf = ImageFont.truetype(SANS_BOLD, 15)
    except Exception:
        lf = ImageFont.load_default()
    draw.text((8, panel_w + 24), "PINK ERA", font=lf, fill=LIGHT_PINK)

    # decorative dots
    for dot_y in [panel_w + 75, panel_w + 90, panel_w + 105]:
        draw.ellipse([panel_w - 18, dot_y - 4,
                      panel_w - 10, dot_y + 4], fill=HOT_PINK)

    return panel


# ─────────────────────────────────────────────────────────────────────────────
def make_thumbnail():
    print("Loading photos…")
    main_img  = load_fixed(os.path.join(BASE, "6aefb1a8-IMG_1635.jpeg"))
    inset_img = load_fixed(os.path.join(BASE, "46fc506e-IMG_1636.jpeg"))

    # ── main portrait: crop face area ─────────────────────────────────────────
    mw, mh = main_img.size
    # crop top 82% (removes street at bottom)
    face = main_img.crop((0, 0, mw, int(mh * 0.82)))

    print("Applying digital makeup…")
    face = apply_makeup(face)

    # resize to fill canvas height + bleed
    ph = int(H * 1.05)
    pw = int(ph * face.size[0] / face.size[1])
    face_r = face.resize((pw, ph), Image.LANCZOS)

    # ── canvas ────────────────────────────────────────────────────────────────
    print("Building layout…")
    canvas = grad_bg(W, H)

    # right panel
    rp_w = int(W * 0.32)
    rp = build_right_panel(inset_img, rp_w, H)
    canvas.paste(rp, (W - rp_w, 0))

    # paste portrait (shifted left so face is in left-centre)
    port_x = int(W * 0.07)
    port_y = int((H - ph) // 2)
    canvas.paste(face_r, (port_x, port_y))

    # ── portrait edge vignette / fade into dark right side ────────────────────
    fade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    fade_start = int(W * 0.52)
    fade_end   = int(W * 0.68)
    for x in range(fade_start, fade_end):
        t = (x - fade_start) / (fade_end - fade_start)
        alpha = int(200 * t)
        fd.line([(x, 0), (x, H)], fill=(*DARK_BG, alpha))
    # left vignette
    for x in range(60):
        a = int(160 * (1 - x / 60))
        fd.line([(x, 0), (x, H)], fill=(*DARK_BG, a))
    # bottom vignette
    for y in range(H - 60, H):
        a = int(140 * ((y - (H - 60)) / 60))
        fd.line([(0, y), (W, y)], fill=(*DARK_BG, a))
    canvas = alpha_paste(canvas, fade)

    # ── pink splashes (atmosphere) ────────────────────────────────────────────
    splash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(splash)
    sd.ellipse([-100, -100, 300, 240], fill=(255, 40, 130, 28))
    sd.ellipse([W - 300, H - 220, W + 100, H + 80], fill=(180, 10, 80, 25))
    splash = splash.filter(ImageFilter.GaussianBlur(70))
    canvas = alpha_paste(canvas, splash)

    # ── decorative ring (top-right) ───────────────────────────────────────────
    ring_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rl = ImageDraw.Draw(ring_layer)
    rl.ellipse([830, -160, 1180, 190], outline=(*HOT_PINK, 55), width=3)
    rl.ellipse([845, -145, 1165, 175], outline=(*LIGHT_PINK, 30), width=2)
    canvas = alpha_paste(canvas, ring_layer)

    # ── sparkle dots ─────────────────────────────────────────────────────────
    rng = np.random.default_rng(7)
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    spd = ImageDraw.Draw(sp)
    for _ in range(100):
        sx = int(rng.integers(0, W))
        sy = int(rng.integers(0, H))
        sr = int(rng.integers(1, 3))
        al = int(rng.integers(50, 160))
        spd.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                    fill=(255, 200, 220, al))
    sp = sp.filter(ImageFilter.GaussianBlur(0.4))
    canvas = alpha_paste(canvas, sp)

    # ── circular inset (bottom-left) ─────────────────────────────────────────
    ci_size = 195
    iw, ih = inset_img.size
    sq = min(iw, ih)
    ic = inset_img.crop(((iw - sq) // 2, 0, (iw + sq) // 2, sq))
    circ = circle_crop(ic, ci_size)

    # multi-layer ring
    ring_total = ci_size + 14
    ring_img = Image.new("RGBA", (ring_total, ring_total), (0, 0, 0, 0))
    ImageDraw.Draw(ring_img).ellipse([0, 0, ring_total, ring_total],
                                      fill=(*HOT_PINK, 255))
    ImageDraw.Draw(ring_img).ellipse([4, 4, ring_total - 4, ring_total - 4],
                                      fill=(*LIGHT_PINK, 255))
    ring_img.paste(circ, (7, 7), circ)

    cx0, cy0 = 48, H - ring_total - 48
    canvas = alpha_paste(canvas, ring_img, (cx0, cy0))

    # arc text around circle
    c_mid_x = cx0 + ring_total // 2
    c_mid_y = cy0 + ring_total // 2
    draw_arc_text(canvas, "* PINK ERA * RESET WITH ME",
                  c_mid_x, c_mid_y,
                  ring_total // 2 + 20,
                  font_size=15, start_deg=185, end_deg=355,
                  color=LIGHT_PINK)

    # ── typography ────────────────────────────────────────────────────────────
    draw = ImageDraw.Draw(canvas)

    try:
        f_big    = ImageFont.truetype(SERIF_BOLD, 130)
        f_reset  = ImageFont.truetype(SERIF_ITAL, 54)
        f_sub    = ImageFont.truetype(SANS_BOLD,  18)
        f_label  = ImageFont.truetype(SANS_REG,   15)
    except Exception:
        f_big = f_reset = f_sub = f_label = ImageFont.load_default()

    # "weekly" — top spanning left
    outlined(draw, (-8, -22), "weekly", f_big,
             fill=WHITE, stroke=(160, 15, 75), sw=3)

    # "vlog" — continued right
    outlined(draw, (int(W * 0.43), -22), "vlog", f_big,
             fill=WHITE, stroke=(160, 15, 75), sw=3)

    # hot-pink rule under title
    bar_y = 106
    draw.rectangle([0, bar_y, int(W * 0.75), bar_y + 6], fill=HOT_PINK)
    draw.rectangle([0, bar_y + 8, int(W * 0.55), bar_y + 10],
                   fill=(*LIGHT_PINK, 150))

    # "reset with me" italic bottom-right (inside dark panel area)
    rw_x = int(W * 0.55)
    rw_y = int(H * 0.82)
    outlined(draw, (rw_x, rw_y), "reset with me", f_reset,
             fill=CREAM, stroke=(100, 8, 45), sw=2)

    # small star decorators beside "reset with me"
    draw.text((rw_x - 22, rw_y + 10), "*", font=f_sub, fill=HOT_PINK)

    # "weekly vlog" mini badge (top strip above right panel)
    badge_x = W - rp_w + 8
    draw.text((badge_x, 5), "WEEKLY VLOG", font=f_label, fill=LIGHT_PINK)
    draw.line([(badge_x, 22), (badge_x + rp_w - 16, 22)],
              fill=(*HOT_PINK, 120), width=1)

    # ── save ─────────────────────────────────────────────────────────────────
    canvas = canvas.convert("RGB")
    canvas.save(OUT, "JPEG", quality=96)
    print(f"Saved -> {OUT}  ({W}x{H})")


if __name__ == "__main__":
    make_thumbnail()

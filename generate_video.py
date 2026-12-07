#!/usr/bin/env python3
"""Astral Age Sprint: One Minute of Star Magic - procedural vertical video generator.
All visuals drawn procedurally with PIL/numpy; all audio synthesized with numpy.
Renders at 540x960, upscaled to 1080x1920 at encode time. 60s, 24fps.
8 segments x 7.5s, each a distinct shot of the hooded traveller's journey.
"""
import os, math, wave, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 540, 960
FPS = 24
DUR = 60
NFRAMES = FPS * DUR
SEG = 7.5
OUT = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(OUT, "frames")
os.makedirs(FRAMES, exist_ok=True)
rng = np.random.default_rng(1986)

# ---------------------------------------------------------------- palette
INK = (8, 6, 24)          # deep space
CYAN = (90, 230, 255)
PINK = (255, 110, 200)
VIOLET = (150, 90, 255)
GOLD = (255, 205, 110)
WHITE = (235, 245, 255)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

# ---------------------------------------------------------------- backgrounds
def make_nebula(seed, c1, c2, c3, nstars=260):
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H + 220, 0:W + 120].astype(np.float32)
    img = np.zeros((H + 220, W + 120, 3), np.float32)
    base = np.array(INK, np.float32)
    img += base
    blobs = [(r.uniform(0, W + 120), r.uniform(0, H + 220), r.uniform(120, 320),
              [c1, c2, c3][r.integers(0, 3)]) for _ in range(14)]
    for cx, cy, sig, col in blobs:
        d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * sig * sig)
        g = np.exp(-d2)[..., None]
        img += g * np.array(col, np.float32) * r.uniform(0.25, 0.7)
    # dark vignette
    d2 = (((xx - (W + 120) / 2) / ((W + 120) * 0.75)) ** 2 +
          ((yy - (H + 220) / 2) / ((H + 220) * 0.75)) ** 2)
    img *= (1.0 - 0.45 * np.clip(d2 - 0.4, 0, 1))[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    dr = ImageDraw.Draw(im)
    stars = []
    for _ in range(nstars):
        x = r.uniform(0, W + 120); y = r.uniform(0, H + 220)
        s = r.uniform(0.6, 2.2); b = r.uniform(120, 255)
        col = (int(b), int(b * r.uniform(0.85, 1)), 255) if r.random() < 0.5 else (255, int(b * 0.9), int(b * 0.8))
        stars.append((x, y, s, col, r.uniform(0, 6.28), r.uniform(0.5, 2.5)))
    # a few bright hero stars with cross sparkle
    for _ in range(10):
        x = r.uniform(40, W + 80); y = r.uniform(40, H + 180)
        stars.append((x, y, r.uniform(2.5, 3.5), WHITE, 0.0, 0.0))
    return im, stars

BG = [
    make_nebula(11, (60, 20, 110), (200, 40, 120), (20, 90, 180)),
    make_nebula(22, (10, 60, 120), (180, 30, 160), (30, 140, 120)),
    make_nebula(33, (90, 20, 90), (255, 120, 60), (20, 80, 200)),
]

def bg_frame(bgi, t, drift=1.0):
    """Slow drift/pan crop of a precomputed nebula (1080->960 handled by crop)."""
    im, stars = BG[bgi]
    dx = int(30 * math.sin(t * 0.05 * drift) + 30)
    dy = int(40 * math.sin(t * 0.037 * drift + 1.3) + 40)
    frame = im.crop((dx, dy, dx + W, dy + H)).copy()
    dr = ImageDraw.Draw(frame)
    for (x, y, s, col, ph, sp) in stars:
        sx, sy = x - dx, y - dy
        if 0 <= sx < W and 0 <= sy < H:
            tw = 0.55 + 0.45 * math.sin(t * sp + ph)
            a = int(255 * tw)
            r = max(1, int(s))
            dr.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col + (a,))
            if s > 2.4:  # sparkle cross
                L = r * 4
                dr.line([sx - L, sy, sx + L, sy], fill=col + (int(a * 0.7),), width=1)
                dr.line([sx, sy - L, sx, sy + L], fill=col + (int(a * 0.7),), width=1)
    return frame

def glow_layer(frame, draw_fn, blur=6):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    draw_fn(d)
    ov = ov.filter(ImageFilter.GaussianBlur(blur))
    frame.alpha_composite(ov)
    d2 = ImageDraw.Draw(frame)
    draw_fn(d2)

# ---------------------------------------------------------------- characters
def draw_traveller(frame, cx, base_y, s, t, face=False, rim=CYAN):
    """Hooded traveller silhouette. s = height in px. face=True: front view, glowing eyes."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    w = s * 0.42
    sway = math.sin(t * 1.4) * s * 0.008
    # cloak: flowing trapezoid
    top_y = base_y - s
    d.polygon([(cx - w * 0.28 + sway, top_y + s * 0.30),
               (cx + w * 0.28 + sway, top_y + s * 0.30),
               (cx + w * 0.62 + sway * 2, base_y),
               (cx + w * 0.30, base_y - s * 0.06),
               (cx - w * 0.30, base_y - s * 0.06),
               (cx - w * 0.62 + sway * 2, base_y)], fill=(10, 8, 28, 255))
    # shoulders / hood
    d.ellipse([cx - w * 0.34, top_y, cx + w * 0.34, top_y + s * 0.42], fill=(12, 9, 32, 255))
    d.polygon([(cx - w * 0.30, top_y + s * 0.16), (cx, top_y - s * 0.10),
               (cx + w * 0.30, top_y + s * 0.16), (cx, top_y + s * 0.26)],
              fill=(12, 9, 32, 255))
    # face shadow
    if face:
        d.ellipse([cx - w * 0.17, top_y + s * 0.06, cx + w * 0.17, top_y + s * 0.24],
                  fill=(4, 3, 12, 255))
    else:
        d.ellipse([cx - w * 0.15, top_y + s * 0.08, cx + w * 0.15, top_y + s * 0.22],
                  fill=(4, 3, 12, 255))
    # rim light on one side
    d.arc([cx - w * 0.36, top_y - s * 0.02, cx + w * 0.36, top_y + s * 0.44],
          start=300, end=60, fill=rim + (230,), width=max(2, int(s * 0.012)))
    d.line([cx + w * 0.30 + sway * 0.5, top_y + s * 0.32,
            cx + w * 0.60 + sway * 2, base_y - s * 0.02], fill=rim + (180,), width=max(2, int(s * 0.010)))
    frame.alpha_composite(ov)
    if face:
        d2 = ImageDraw.Draw(frame)
        ey = top_y + s * 0.15
        for ex in (cx - w * 0.075, cx + w * 0.075):
            d2.ellipse([ex - s * 0.012, ey - s * 0.008, ex + s * 0.012, ey + s * 0.008],
                       fill=(180, 240, 255, 255))
        glow_layer(frame, lambda dd: dd.ellipse(
            [cx - w * 0.22, top_y + s * 0.02, cx + w * 0.22, top_y + s * 0.26],
            outline=(120, 220, 255, 160), width=3), blur=8)

def draw_sigil(frame, cx, cy, r, t, col=CYAN, rot=0.0, alpha=255):
    def rings(d):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (alpha,), width=3)
        d.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82],
                  outline=col + (int(alpha * 0.7),), width=2)
        for k in range(12):
            a = rot + k * math.pi / 6
            x1 = cx + math.cos(a) * r * 0.88; y1 = cy + math.sin(a) * r * 0.88
            x2 = cx + math.cos(a) * r * 1.0; y2 = cy + math.sin(a) * r * 1.0
            d.line([x1, y1, x2, y2], fill=col + (alpha,), width=3)
            # rune dot
            d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=PINK + (alpha,))
        # rotating triangle
        pts = []
        for k in range(3):
            a = rot * 1.6 + k * 2 * math.pi / 3 - math.pi / 2
            pts.append((cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62))
        d.polygon(pts, outline=GOLD + (alpha,), width=3)
        d.ellipse([cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16],
                  outline=WHITE + (alpha,), width=3)
    glow_layer(frame, rings, blur=7)

def draw_crystal(frame, cx, base_y, h, wdt, col, t, lean=0.0):
    top = (cx + lean * h * 0.25, base_y - h)
    pts = [(cx - wdt / 2, base_y), (cx - wdt * 0.28, base_y - h * 0.55),
           top, (cx + wdt * 0.28, base_y - h * 0.55), (cx + wdt / 2, base_y)]
    d = ImageDraw.Draw(frame)
    d.polygon(pts, fill=tuple(int(c * 0.35) for c in col) + (255,))
    d.polygon([pts[1], top, (cx, base_y)], fill=tuple(int(c * 0.75) for c in col) + (255,))
    d.polygon([top, pts[3], (cx, base_y)], fill=col + (255,))
    d.line([pts[1], top, pts[3]], fill=WHITE + (220,), width=3)
    glow_layer(frame, lambda dd: dd.ellipse(
        [top[0] - 14, top[1] - 14, top[0] + 14, top[1] + 14], fill=WHITE + (200,)), blur=10)

def ground_glow(frame, y, col, width=420):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([W // 2 - width // 2, y - 18, W // 2 + width // 2, y + 18],
              fill=col + (70,))
    frame.alpha_composite(ov.filter(ImageFilter.GaussianBlur(12)))

# ---------------------------------------------------------------- scenes
def scene(frame, seg, lt, t):
    """lt = local time inside segment (0..7.5), t = global time."""
    d = ImageDraw.Draw(frame)
    if seg == 0:  # opening: traveller under bright nebula + sigil
        draw_sigil(frame, W // 2, 330, 150 + 8 * math.sin(t), t * 0.25, CYAN)
        draw_traveller(frame, W // 2, 830, 330, t)
        ground_glow(frame, 832, CYAN)
        # shooting star
        sx = 60 + lt * 55
        d.line([sx, 120, sx - 70, 150], fill=WHITE + (200,), width=2)
    elif seg == 1:  # glowing crystals
        ground_glow(frame, 860, PINK, 480)
        draw_crystal(frame, 130, 880, 420 + 20 * math.sin(t * 0.8), 150, VIOLET, t, lean=-0.08)
        draw_crystal(frame, 300, 890, 560 + 25 * math.sin(t * 0.8 + 1), 190, CYAN, t)
        draw_crystal(frame, 450, 880, 380, 130, PINK, t, lean=0.10)
        draw_traveller(frame, 300, 905, 150, t, rim=PINK)
        # floating shards
        for k in range(7):
            fx = 60 + k * 62 + 12 * math.sin(t + k)
            fy = 260 + 40 * math.sin(t * 0.7 + k * 1.7)
            d.polygon([(fx, fy - 14), (fx + 9, fy), (fx, fy + 14), (fx - 9, fy)],
                      fill=CYAN + (180,))
    elif seg == 2:  # sigil portal
        # light rays
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * 0.16
            x2 = W // 2 + math.cos(a) * 700; y2 = 430 + math.sin(a) * 700
            od.line([W // 2, 430, x2, y2], fill=CYAN + (26,), width=26)
        frame.alpha_composite(ov.filter(ImageFilter.GaussianBlur(6)))
        draw_sigil(frame, W // 2, 430, 210 + 10 * math.sin(t * 1.2), t * 0.5, PINK)
        draw_sigil(frame, W // 2, 430, 130, -t * 0.8, GOLD, rot=0.4)
        draw_traveller(frame, W // 2, 880, 240, t, rim=PINK)
        ground_glow(frame, 882, PINK)
    elif seg == 3:  # floating chrome city
        # distant planet
        d.ellipse([380, 90, 540, 250], fill=(255, 190, 120, 255))
        d.ellipse([360, 150, 560, 190], fill=(255, 210, 160, 200))
        glow_layer(frame, lambda dd: dd.ellipse([380, 90, 540, 250],
                    outline=(255, 200, 130, 200), width=4), blur=10)
        # towers
        for k, (tx, tw, th) in enumerate([(60, 90, 420), (170, 120, 560), (310, 100, 480), (420, 110, 620)]):
            top = 700 - th + 40 * math.sin(t * 0.5 + k)
            grad = np.linspace(0.25, 1.0, int(th))
            for yy in range(0, int(th), 6):
                c = lerp((40, 50, 90), (200, 220, 255), grad[yy])
                d.rectangle([tx, top + yy, tx + tw, top + yy + 6], fill=c + (255,))
            d.rectangle([tx, top, tx + tw, top + 8], fill=CYAN + (255,))
            for wy in range(int(top) + 30, 700, 34):
                for wx in range(tx + 12, tx + tw - 10, 26):
                    if (wx + wy) % 3 == 0:
                        d.rectangle([wx, wy, wx + 12, wy + 8],
                                    fill=(PINK if (wx // 26) % 2 else GOLD) + (220,))
            d.polygon([(tx, 700), (tx + tw, 700), (tx + tw * 0.7, 730), (tx + tw * 0.3, 730)],
                      fill=(30, 30, 60, 255))
        # floating platform + traveller
        d.polygon([(150, 780), (390, 780), (350, 820), (190, 820)], fill=(25, 25, 55, 255))
        d.line([150, 780, 390, 780], fill=CYAN + (220,), width=3)
        draw_traveller(frame, 270, 782, 170, t)
    elif seg == 4:  # star storm
        cx, cy = W // 2, 430
        for k in range(90):
            a = k * 0.0698 + t * 0.12
            r0 = 30 + (k * 37 + t * 260) % 520
            r1 = r0 + 40 + (k % 5) * 14
            x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 1.4
            x1, y1 = cx + math.cos(a) * r1, cy + math.sin(a) * r1 * 1.4
            col = CYAN if k % 3 else (PINK if k % 3 == 1 else WHITE)
            d.line([x0, y0, x1, y1], fill=col + (200,), width=2)
        glow_layer(frame, lambda dd: dd.ellipse([cx - 70, cy - 70, cx + 70, cy + 70],
                    fill=(255, 240, 200, 90)), blur=18)
        draw_traveller(frame, W // 2, 840, 300, t, rim=GOLD)
        draw_sigil(frame, cx, cy, 90, t * 0.4, GOLD, alpha=200)
    elif seg == 5:  # temple of light
        # light beams
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for bx in (120, 270, 420):
            od.polygon([(bx - 26, 0), (bx + 26, 0), (bx + 70, 960), (bx - 70, 960)],
                       fill=(255, 240, 190, 42))
        frame.alpha_composite(ov.filter(ImageFilter.GaussianBlur(8)))
        # pillars
        for px in (80, 200, 340, 460):
            d.rectangle([px - 22, 240, px + 22, 900], fill=(120, 130, 190, 255))
            d.rectangle([px - 30, 240, px + 30, 258], fill=(200, 220, 255, 255))
            d.line([px - 22, 240, px - 22, 900], fill=CYAN + (200,), width=3)
        # glowing orb
        glow_layer(frame, lambda dd: dd.ellipse([W // 2 - 70, 300, W // 2 + 70, 440],
                    fill=(255, 250, 220, 255)), blur=16)
        d.ellipse([W // 2 - 55, 315, W // 2 + 55, 425], fill=(255, 252, 235, 255))
        draw_traveller(frame, W // 2, 900, 260, t, rim=GOLD)
        ground_glow(frame, 902, GOLD, 460)
    elif seg == 6:  # star bridge journey
        # bridge arc
        pts = []
        for k in range(41):
            u = k / 40
            x = 40 + u * (W - 80)
            y = 780 - 260 * math.sin(u * math.pi) + 30 * math.sin(t * 2 + u * 6)
            pts.append((x, y))
        glow_layer(frame, lambda dd: dd.line(pts, fill=CYAN + (200,), width=10), blur=8)
        d.line(pts, fill=WHITE + (255,), width=3)
        # planets
        d.ellipse([60, 130, 170, 240], fill=(255, 150, 120, 255))
        d.ellipse([400, 90, 480, 170], fill=(120, 200, 255, 255))
        # traveller walking along bridge
        u = 0.5 + 0.28 * math.sin(lt * 0.9)
        tx = 40 + u * (W - 80)
        ty = 780 - 260 * math.sin(u * math.pi) + 30 * math.sin(t * 2 + u * 6)
        draw_traveller(frame, tx, ty + 6, 200, t)
        # floating crystals along the way
        for k in range(5):
            fx = 70 + k * 95
            fy = 500 + 60 * math.sin(t + k * 2)
            d.polygon([(fx, fy - 16), (fx + 10, fy), (fx, fy + 16), (fx - 10, fy)],
                      fill=PINK + (200,))
    else:  # seg 7: traveller returns, faces camera
        draw_sigil(frame, W // 2, 400, 260 + 12 * math.sin(t), t * 0.3, GOLD)
        draw_sigil(frame, W // 2, 400, 180, -t * 0.5, CYAN, rot=0.5)
        # bright aura
        glow_layer(frame, lambda dd: dd.ellipse([W // 2 - 130, 180, W // 2 + 130, 620],
                    fill=(255, 230, 170, 70)), blur=24)
        draw_traveller(frame, W // 2, 880, 560, t, face=True, rim=GOLD)
        ground_glow(frame, 882, GOLD, 500)
        # rising embers
        for k in range(24):
            ex = (k * 47 + 30) % W
            ey = 900 - ((t * 90 + k * 53) % 850)
            d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=GOLD + (220,))

# ---------------------------------------------------------------- audio
def synth_audio(path):
    sr = 44100
    n = sr * DUR
    t = np.arange(n) / sr
    out = np.zeros(n, np.float32)
    # chord roots (Hz): Am9, Fmaj7, Cmaj7, Gadd9, Em7, Dm7, Fmaj7, Am9 - one per segment
    chords = [
        [110.0, 164.81, 246.94, 293.66, 329.63],
        [87.31, 130.81, 174.61, 220.0, 261.63],
        [130.81, 164.81, 196.0, 246.94, 293.66],
        [98.0, 146.83, 196.0, 246.94, 293.66],
        [82.41, 123.47, 164.81, 196.0, 246.94],
        [73.42, 110.0, 146.83, 174.61, 220.0],
        [87.31, 130.81, 174.61, 220.0, 261.63],
        [110.0, 164.81, 246.94, 293.66, 329.63],
    ]
    # pad: slow attack/release per chord
    for ci, freqs in enumerate(chords):
        s0 = int(ci * SEG * sr); s1 = int(min((ci + 1) * SEG, DUR) * sr)
        seg_t = t[s0:s1] - ci * SEG
        env = np.minimum(1.0, seg_t / 2.0) * np.minimum(1.0, (SEG - seg_t) / 2.0 + 0.15)
        env = np.clip(env, 0, 1) ** 1.5
        for f in freqs:
            for det in (-1.002, 1.002):
                out[s0:s1] += 0.05 * env * np.sin(2 * np.pi * f * det * t[s0:s1])
                out[s0:s1] += 0.02 * env * np.sin(2 * np.pi * f * 2 * det * t[s0:s1])
    # soft arpeggio: pentatonic plucks every 0.5s
    scale = [220.0, 261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25]
    arp_rng = np.random.default_rng(7)
    for k in range(int(DUR / 0.5)):
        s0 = int(k * 0.5 * sr)
        f = scale[arp_rng.integers(0, len(scale))]
        L = int(0.9 * sr)
        tt = np.arange(L) / sr
        pluck = np.exp(-tt * 4.5) * np.sin(2 * np.pi * f * tt)
        pluck += 0.4 * np.exp(-tt * 7) * np.sin(2 * np.pi * f * 2 * tt)
        e = min(L, n - s0)
        out[s0:s0 + e] += 0.16 * pluck[:e]
    # shimmer: high airy sines with slow tremolo
    for f in (1760.0, 2093.0, 2637.0):
        out += 0.012 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + f)) * np.sin(2 * np.pi * f * t)
    # sub bass root
    for ci, freqs in enumerate(chords):
        s0 = int(ci * SEG * sr); s1 = int(min((ci + 1) * SEG, DUR) * sr)
        seg_t = t[s0:s1] - ci * SEG
        env = np.clip(np.minimum(1.0, seg_t / 1.5) * np.minimum(1.0, (SEG - seg_t) / 1.5), 0, 1)
        out[s0:s1] += 0.06 * env * np.sin(2 * np.pi * freqs[0] * 0.5 * t[s0:s1])
    # gentle fade in/out overall
    out *= np.minimum(1.0, t / 1.0) * np.minimum(1.0, (DUR - t) / 2.0 + 0.2)
    out = np.clip(out, -1, 1)
    peak = np.max(np.abs(out))
    out = (out / peak * 0.85)
    stereo = np.stack([out, out * 0.98], axis=1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return peak

# ---------------------------------------------------------------- main
def main():
    print("synth audio...", flush=True)
    synth_audio(os.path.join(OUT, "audio.wav"))
    for i in range(NFRAMES):
        t = i / FPS
        seg = min(7, int(t // SEG))
        lt = t - seg * SEG
        frame = bg_frame(seg % 3, t)
        scene(frame, seg, lt, t)
        frame.convert("RGB").save(os.path.join(FRAMES, f"f{i:04d}.png"))
        if i % 240 == 0:
            print(f"frame {i}/{NFRAMES} seg {seg}", flush=True)
    print("frames done", flush=True)

if __name__ == "__main__":
    main()

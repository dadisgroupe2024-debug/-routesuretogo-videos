import os, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/truetype/google-fonts/"
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
BLUE, BLACK, YEL, ORA = (40, 88, 246), (17, 17, 17), (255, 199, 26), (255, 90, 31)
CREAM, WHITE = (241, 237, 227), (255, 255, 255)
GREEN, RED = (34, 160, 90), (226, 50, 50)
LGREEN, LRED = (228, 244, 234), (252, 232, 230)

def F(w, s): return ImageFont.truetype(FD + f"Poppins-{w}.ttf", s)
_ef = ImageFont.truetype(EMO, 109)
_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=_ef, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox())
        r = size / max(im.size)
        _ec[k] = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return _ec[k]

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def card(w, h, fill=WHITE, border=BLACK, shadow=BLACK, r=34, bw=7, off=14):
    im = Image.new("RGBA", (w + off, h + off), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow: d.rounded_rectangle((off, off, w + off - 1, h + off - 1), r, fill=shadow)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=border, width=bw)
    return im

def flag(h):
    w = int(h * 1.6); im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    sh = h / 5
    for i in range(5):
        d.rectangle((0, i * sh, w, (i + 1) * sh), fill=(0, 106, 78) if i % 2 == 0 else (255, 206, 0))
    s = 3 * sh
    d.rectangle((0, 0, s, s), fill=(210, 16, 52))
    cx, cy, R = s / 2, s / 2, s * 0.36
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = R if k % 2 == 0 else R * 0.4
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=WHITE)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 6, fill=255)
    im.putalpha(m); return im

def pill(text, fill=BLACK, fg=WHITE, shadow=ORA, size=56, withflag=True):
    f = F("Bold", size); tw = f.getlength(text)
    fl = flag(int(size * 0.95)) if withflag else None
    pad = 44; gap = 22 if fl else 0
    w = int(tw + 2 * pad + (fl.width + gap if fl else 0)); h = int(size * 2.0)
    im = card(w, h, fill=fill, border=fill, shadow=shadow, r=h // 2, bw=1, off=12)
    d = ImageDraw.Draw(im); x = pad
    if fl: im.alpha_composite(fl, (x, (h - fl.height) // 2)); x += fl.width + gap
    d.text((x, h / 2), text, font=f, fill=fg, anchor="lm")
    return im

def textimg(text, size, color=BLACK, weight="Bold", maxw=940, lh=1.18, align="center"):
    f = F(weight, size); lines = wrap(text, f, maxw)
    w = int(max(f.getlength(l) for l in lines)) + 10; hh = int(size * lh)
    im = Image.new("RGBA", (w, hh * len(lines) + 10)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (w - f.getlength(l)) / 2 if align == "center" else 0
        d.text((x, i * hh + 4), l, font=f, fill=color)
    return im

def mark(ok, size=64):
    im = Image.new("RGBA", (size, size)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=GREEN if ok else RED)
    s = size
    if ok: d.line([(s * .27, s * .52), (s * .44, s * .68), (s * .74, s * .34)], fill=WHITE, width=int(s * .12), joint="curve")
    else:
        d.line([(s * .32, s * .32), (s * .68, s * .68)], fill=WHITE, width=int(s * .12))
        d.line([(s * .68, s * .32), (s * .32, s * .68)], fill=WHITE, width=int(s * .12))
    return im

def row(em, text, ok=True, w=900, size=46):
    f = F("Bold", size); lines = wrap(text, f, w - 260)
    h = max(120, int(len(lines) * size * 1.25 + 50))
    im = card(w, h, fill=LGREEN if ok else LRED, shadow=None, r=24, bw=5, off=0)
    d = ImageDraw.Draw(im)
    if em: e = emoji(em, 70); im.alpha_composite(e, (30, (h - e.height) // 2))
    y0 = (h - len(lines) * size * 1.25) / 2
    for i, l in enumerate(lines): d.text((130, y0 + i * size * 1.25), l, font=f, fill=BLACK)
    m = mark(ok, 66); im.alpha_composite(m, (w - 100, (h - 66) // 2))
    return im

def header(em, small, big, w=960):
    h = 190; im = card(w, h)
    d = ImageDraw.Draw(im)
    sq = card(130, 130, fill=BLUE, shadow=None, r=22, bw=5); im.alpha_composite(sq, (30, 30))
    e = emoji(em, 86); im.alpha_composite(e, (30 + (130 - e.width) // 2, 30 + (130 - e.height) // 2))
    d.text((190, 58), small, font=F("Regular", 40), fill=(90, 90, 90), anchor="lm")
    d.text((190, 122), big, font=F("Bold", 64), fill=BLACK, anchor="lm")
    return im

def quote(text, w=960):
    t = textimg("« " + text + " »", 58, BLACK, "Bold", maxw=w - 120)
    h = t.height + 90; im = card(w, h, fill=WHITE)
    im.alpha_composite(t, ((w - t.width) // 2, 45)); return im

def stamp(text, color):
    f = F("Bold", 64); w = int(f.getlength(text) + 70); h = 110
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=color, outline=BLACK, width=6)
    d.text((w / 2, h / 2 + 2), text, font=f, fill=WHITE, anchor="mm")
    return im.rotate(-8, expand=True, resample=Image.BICUBIC)

def verite(text, w=960):
    f = F("Bold", 50); lines = wrap(text, f, w - 200)
    h = int(len(lines) * 50 * 1.25 + 80)
    im = card(w, h, fill=YEL); d = ImageDraw.Draw(im)
    m = mark(True, 80); im.alpha_composite(m, (34, (h - 80) // 2))
    for i, l in enumerate(lines): d.text((140, 40 + i * 62), l, font=f, fill=BLACK)
    return im

# ---------- dynamic elements ----------
class Bar:
    """animated horizontal bar"""
    def __init__(self, label, frac, color, w=900, sub="", reverse=False, dur=0.9):
        self.label, self.frac, self.color, self.w, self.sub = label, frac, color, w, sub
        self.reverse, self.dur = reverse, dur
    def draw(self, p):
        w, h = self.w, 150; im = Image.new("RGBA", (w + 10, h)); d = ImageDraw.Draw(im)
        d.text((0, 0), self.label, font=F("Bold", 44), fill=BLACK)
        d.text((w, 0), self.sub, font=F("Bold", 44), fill=self.color, anchor="ra")
        d.rounded_rectangle((0, 72, w, 132), 30, fill=(225, 220, 208), outline=BLACK, width=5)
        fw = max(0, (w - 10) * self.frac * p)
        if fw > 40: d.rounded_rectangle((5, 77, 5 + fw, 127), 25, fill=self.color)
        return im

def ease_back(x):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# ---------- scenes ----------
TOPIC = "Moto : le casque"
scenes = []
def S(base, els, icons): scenes.append(dict(base=base, els=els, icons=icons))
def src(t): return textimg("Source : " + t, 34, (90, 90, 90), "Medium", maxw=900)
S(6.5, [
    (0.0, 540, 400, textimg("Si tu montes sur une moto, regarde jusqu'au bout…", 58, BLACK, maxw=960), "pop"),
    (0.4, 540, 570, emoji("🏍️", 200), "pop"),
    (2.6, 540, 820, textimg("3 ERREURS", 120, BLUE), "pop"),
    (3.0, 540, 970, textimg("avec le casque", 66, BLACK), "pop"),
    (3.8, 540, 1110, pill("qui peuvent te coûter la vie", fill=YEL, fg=BLACK, shadow=BLACK, size=52, withflag=False), "pop"),
], ["🪖", "⚠️", "🏍️"])
S(7.0, [
    (0.0, 540, 400, header("📊", "Au Togo", "Les plus touchés"), "pop"),
    (0.8, 540, 650, row("🏍️", "Les motocyclistes", False), "pop"),
    (3.4, 540, 830, verite("Un bon casque divise le risque de décès par 6."), "pop"),
    (3.8, 540, 1080, src("ministère de la Sécurité (bilan S1 2026) ; OMS"), "pop"),
], ["📊", "🪖"])
S(7.5, [
    (0.0, 540, 400, header("🔓", "Erreur 1/3", "Pas attaché"), "pop"),
    (0.6, 540, 630, stamp("DANGER", RED), "stamp"),
    (2.0, 540, 820, row("💥", "Au premier choc, il s'envole", False), "pop"),
    (4.5, 540, 1010, verite("Attache toujours la jugulaire."), "pop"),
], ["🔓", "💥"])
S(8.0, [
    (0.0, 540, 400, header("👥", "Erreur 2/3", "Le passager"), "pop"),
    (0.6, 540, 630, stamp("DANGER", RED), "stamp"),
    (3.0, 540, 820, row("🧑", "Ton passager a une tête aussi", False), "pop"),
    (5.0, 540, 1010, verite("Au zémidjan : demande un casque."), "pop"),
], ["👥", "🛵"])
S(8.5, [
    (0.0, 540, 400, header("🪖", "Erreur 3/3", "Abîmé, trop grand"), "pop"),
    (0.6, 540, 630, stamp("DANGER", RED), "stamp"),
    (3.6, 540, 820, row("🚫", "Il ne protège plus", False), "pop"),
    (5.2, 540, 1000, verite("À ta taille et en bon état."), "pop"),
], ["🪖", "📏"])
S(6.5, [
    (0.0, 540, 410, emoji("💬", 180), "pop"),
    (0.3, 540, 640, textimg("Commente « CASQUE »", 84, BLUE, maxw=1000), "pop"),
    (0.8, 540, 770, textimg("si tu l'attaches à chaque trajet", 54, BLACK, maxw=940), "pop"),
    (2.6, 540, 960, pill("Prudence = Vie", size=64), "pop"),
    (3.3, 540, 1140, pill("Suis @routesuretogo", fill=BLUE, shadow=BLACK, size=60, withflag=False), "pop"),
], ["💬", "❤️", "🔔"])

# ---------- timing with voice ----------
def wavdur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VOFF = 0.3
for i, sc in enumerate(scenes):
    vd = wavdur(f"{D}/ep07e/wav/s{i}.wav"); sc["vd"] = vd
    need = vd + VOFF + 1.1
    k = max(1.0, need / sc["base"])
    sc["dur"] = sc["base"] * k
    sc["els"] = [(t * k,) + e[1:] for (t, *_), e in zip(sc["els"], sc["els"])]
starts = np.cumsum([0] + [s["dur"] for s in scenes])
TOTAL = starts[-1]

import addons
_wp = [f"{D}/ep07e/wav/s{i}.wav" for i in range(len(scenes))]
_cl = open(f"{D}/ep07e/caps.txt", encoding="utf-8").read().strip().split("\n")
CAPS = addons.build_captions(_wp, _cl, starts, VOFF)
ENDDUR = 2.2
TOTAL = TOTAL + ENDDUR
print("durations", [round(s["dur"], 2) for s in scenes], "total", round(TOTAL, 2))

# ---------- background (décor « écran ») ----------
bg = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(bg)
for y in range(20, H, 48):
    for x in range(20, W, 48): d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(214, 207, 192))
# fond extérieur : dégradé bleu nuit -> bleu Route Sûre + halos
yy = np.linspace(0, 1, H)[:, None, None]
c1 = np.array([12, 22, 70]); c2 = np.array([40, 88, 246]); c3 = np.array([20, 40, 140])
grad = np.where(yy < 0.6, c1 + (c2 - c1) * (yy / 0.6), c2 + (c3 - c2) * ((yy - 0.6) / 0.4))
OUT = Image.fromarray(np.repeat(grad, W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
glow = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(glow)
for (cx, cy, r, col) in [(150, 300, 260, (255, 199, 26, 60)), (950, 1250, 320, (255, 90, 31, 55)), (900, 250, 180, (255, 255, 255, 30))]:
    gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
from PIL import ImageFilter
glow = glow.filter(ImageFilter.GaussianBlur(90)); OUT.alpha_composite(glow)
# écran (moniteur)
SX0, SY0, SW, SH = 70, 345, 940, 992          # zone d'affichage
CROP = (0, 360, 1080, 360 + int(SH * 1080 / SW))
mon = Image.new("RGBA", (W, H)); md = ImageDraw.Draw(mon)
md.rounded_rectangle((SX0 - 26 + 14, SY0 - 26 + 18, SX0 + SW + 26 + 14, SY0 + SH + 80 + 18), 44, fill=(0, 0, 0, 90))
md.rounded_rectangle((SX0 - 26, SY0 - 26, SX0 + SW + 26, SY0 + SH + 80), 44, fill=(17, 17, 17))
md.rounded_rectangle((SX0 - 26, SY0 + SH + 8, SX0 + SW + 26, SY0 + SH + 80), 30, fill=(238, 238, 242))
md.rectangle((SX0 - 26, SY0 + SH + 8, SX0 + SW + 26, SY0 + SH + 40), fill=(238, 238, 242))
fl = flag(30); mon.alpha_composite(fl, (540 - fl.width // 2, SY0 + SH + 30))
md.polygon([(490, SY0 + SH + 80), (590, SY0 + SH + 80), (610, SY0 + SH + 140), (470, SY0 + SH + 140)], fill=(200, 200, 210))
md.rounded_rectangle((400, SY0 + SH + 136, 680, SY0 + SH + 156), 10, fill=(225, 225, 232))
md.ellipse((SX0 + SW // 2 - 6, SY0 - 18, SX0 + SW // 2 + 6, SY0 - 6), fill=(60, 60, 60))
mask = Image.new("L", (SW, SH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, SW - 1, SH - 1), 18, fill=255)
TOP = pill(TOPIC)
ICON_POS = [(995, 335), (95, 1190), (985, 1290)]
_tiles = {}
def tile(em):
    if em not in _tiles:
        t = card(150, 150, fill=WHITE, border=WHITE, shadow=(0, 0, 0, 70), r=36, bw=1, off=10)
        e = emoji(em, 96); t.alpha_composite(e, ((150 - e.width) // 2, (150 - e.height) // 2)); _tiles[em] = t
    return _tiles[em]

def render(t):
    if t >= starts[-1]:
        fr = addons.endslate(t - starts[-1], emoji); dd = ImageDraw.Draw(fr)
        dd.rounded_rectangle((60, 1838, 1020, 1856), 9, fill=(60, 60, 70))
        dd.rounded_rectangle((60, 1838, 60 + 960 * min(1, t / TOTAL), 1856), 9, fill=BLUE)
        return fr.convert("RGB")
    si = int(np.searchsorted(starts, t, side="right") - 1); si = min(si, len(scenes) - 1)
    sc = scenes[si]; lt = t - starts[si]
    fr = bg.copy()
    fade = 1.0
    if si < len(scenes) - 1 and sc["dur"] - lt < 0.25: fade = max(0, (sc["dur"] - lt) / 0.25)
    for (t0, cx, ty, obj, kind) in sc["els"]:
        if lt < t0: continue
        x = min(1, (lt - t0) / 0.35)
        if isinstance(obj, Bar):
            p = min(1, (lt - t0) / obj.dur)
            if not obj.reverse: p = 1 - (1 - p) ** 3
            im = obj.draw(p); s = min(1, ease_back(min(1, (lt - t0) / 0.3)))
        else:
            im = obj
            if kind == "stamp":
                xx = min(1, (lt - t0) / 0.25); s = 1.8 - 0.8 * xx
            else: s = ease_back(x)
        s = max(0.01, s)
        if abs(s - 1) > 1e-3:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
        a = min(1, x * 2.5) * fade
        if a < 1:
            im = im.copy(); al = im.getchannel("A").point(lambda v: int(v * a)); im.putalpha(al)
        oy = ty + (obj.height if not isinstance(obj, Bar) else 150) * (1 - s) / 2
        fr.alpha_composite(im, (int(cx - im.width / 2), int(oy)))
    scr = fr.crop(CROP).resize((SW, SH), Image.BILINEAR)
    out = OUT.copy(); out.alpha_composite(mon)
    out.paste(scr, (SX0, SY0), mask)
    # petit zoom d'entrée de l'écran au début
    # icônes flottantes qui « sortent » de l'écran
    for k, em in enumerate(sc["icons"]):
        t0 = 0.25 + 0.35 * k
        if lt < t0: continue
        x = min(1, (lt - t0) / 0.4); s = max(0.01, ease_back(x)) * (fade * 0.3 + 0.7 if fade < 1 else 1)
        tl = tile(em)
        if fade < 1:
            tl = tl.copy(); tl.putalpha(tl.getchannel("A").point(lambda v: int(v * fade)))
        if abs(s - 1) > 1e-3: tl = tl.resize((max(1, int(tl.width * s)), max(1, int(tl.height * s))), Image.BILINEAR)
        px, py = ICON_POS[k % 3]
        py += 10 * math.sin(2 * math.pi * (lt * 0.6 + k * 0.33))
        out.alpha_composite(tl, (int(px - tl.width / 2), int(py - tl.height / 2)))
    out.alpha_composite(TOP, ((W - TOP.width) // 2, 200))
    addons.draw_caption(out, CAPS, t)
    dd = ImageDraw.Draw(out)
    dd.rounded_rectangle((60, 1838, 1020, 1856), 9, fill=(255, 255, 255, 70))
    dd.rounded_rectangle((60, 1838, 60 + max(18, 960 * t / TOTAL), 1856), 9, fill=YEL)
    return out.convert("RGB")

# ---------- audio ----------
SR = 44100; N = int(TOTAL * SR) + SR
mix = np.zeros(N)
def wavarr(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; r = w.getframerate()
    if r != SR: a = np.interp(np.arange(0, len(a), r / SR), np.arange(len(a)), a)
    return a
voice = np.zeros(N)
for i, sc in enumerate(scenes):
    a = wavarr(f"{D}/ep07e/wav/s{i}.wav"); s0 = int((starts[i] + VOFF) * SR); voice[s0:s0 + len(a)] += a * 0.95
# music: soft chords + plucks, 100 bpm
bpm = 100; beat = 60 / bpm; t = np.arange(N) / SR
chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
music = np.zeros(N)
for b in range(int(TOTAL / beat) + 2):
    ch = chords[(b // 4) % 4]; s0 = int(b * beat * SR); L = int(beat * SR)
    tt = np.arange(L) / SR; env = np.exp(-tt * 3.0)
    seg = sum(np.sin(2 * np.pi * f * tt) * 0.5 + np.sin(2 * np.pi * 2 * f * tt) * 0.12 for f in ch) * env * 0.18
    note = ch[(b * 2) % 3] * 2
    seg += np.sin(2 * np.pi * note * tt) * np.exp(-tt * 9) * 0.25 * (b % 2 == 1)
    bass = np.sin(2 * np.pi * ch[0] / 2 * tt) * np.exp(-tt * 4) * 0.3
    seg = seg + bass
    e = min(N, s0 + L); music[s0:e] += seg[:e - s0]
# kick-ish soft
for b in range(int(TOTAL / beat) + 1):
    s0 = int(b * beat * SR); L = int(0.15 * SR); tt = np.arange(L) / SR
    k = np.sin(2 * np.pi * (90 - 200 * tt) * tt) * np.exp(-tt * 25) * 0.35
    e = min(N, s0 + L); music[s0:e] += k[:e - s0]
music /= np.abs(music).max()
fade_end = np.clip((TOTAL - t) / 1.5, 0, 1); fade_in = np.clip(t / 0.5, 0, 1)
music *= fade_end * fade_in
# pops
pops = np.zeros(N)
for i, sc in enumerate(scenes):
    for (t0, *_r) in sc["els"]:
        s0 = int((starts[i] + t0) * SR); L = int(0.09 * SR); tt = np.arange(L) / SR
        p = np.sin(2 * np.pi * (600 + 2500 * tt) * tt) * np.exp(-tt * 45) * 0.22
        e = min(N, s0 + L); pops[s0:e] += p[:e - s0]
vrms = np.sqrt(np.mean(voice[voice != 0] ** 2))
mrms = np.sqrt(np.mean(music ** 2))
music *= (vrms * 0.30) / mrms
out = voice + music + pops * (vrms / 0.1) * 0.5
out = out / max(1, np.abs(out).max() / 0.95)
with wave.open(f"{D}/ep07e/audio.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out[:int(TOTAL * SR)] * 32767).astype(np.int16).tobytes())

if len(sys.argv) > 1 and sys.argv[1] == "frames":
    for tt in map(float, sys.argv[2:]): render(tt).save(f"{D}/ep07e/chk_{tt:05.1f}.png")
    sys.exit()

out_mp4 = sys.argv[1] if len(sys.argv) > 1 else f"{D}/out.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", f"{D}/ep07e/audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_mp4], stdin=subprocess.PIPE)
for f in range(int(TOTAL * FPS)):
    p.stdin.write(render(f / FPS).tobytes())
p.stdin.close(); p.wait(); print("done", out_mp4)

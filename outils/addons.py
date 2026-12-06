# Sous-titres mot à mot + écran final « barre de recherche »
import wave, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/truetype/google-fonts/"

def _wav(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        return a, w.getframerate()

def sentence_spans(path, k):
    """Return k (start,end) spans in seconds, one per sentence, using silence gaps."""
    a, sr = _wav(path); hop = int(sr * 0.02)
    e = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
    th = max(e.max() * 0.04, 1e-3); sp = e > th
    idx = np.where(sp)[0]
    if len(idx) == 0: return [(0, len(a) / sr)] * k
    s0, s1 = idx[0], idx[-1] + 1
    gaps = []; i = s0
    while i < s1:
        if not sp[i]:
            j = i
            while j < s1 and not sp[j]: j += 1
            if (j - i) * 0.02 >= 0.15: gaps.append((j - i, i, j))
            i = j
        else: i += 1
    gaps = sorted(sorted(gaps, reverse=True)[:k - 1], key=lambda g: g[1])
    bounds = [s0] + [x for g in gaps for x in (g[1], g[2])] + [s1]
    spans = [(bounds[2 * m] * 0.02, bounds[2 * m + 1] * 0.02) for m in range(len(bounds) // 2)]
    if len(spans) != k:  # fallback: proportional over whole speech
        return None, (s0 * 0.02, s1 * 0.02)
    return spans, None

def chunks(sentence, maxw=3):
    w = sentence.split(); out = []
    i = 0
    while i < len(w):
        n = maxw if len(w) - i != maxw + 1 else 2
        out.append(" ".join(w[i:i + n])); i += n
    return out

def build_captions(wav_paths, caps_lines, starts, voff):
    caps = []
    for si, (p, line) in enumerate(zip(wav_paths, caps_lines)):
        sents = [s.strip() for s in line.split("|") if s.strip()]
        spans, whole = sentence_spans(p, len(sents))
        if spans is None:
            tot = sum(len(s) for s in sents); t = whole[0]; spans = []
            for s in sents:
                d = (whole[1] - whole[0]) * len(s) / tot; spans.append((t, t + d)); t += d
        for s, (a, b) in zip(sents, spans):
            cs = chunks(s); tot = sum(len(c) + 1 for c in cs); t = a
            for c in cs:
                d = (b - a) * (len(c) + 1) / tot
                caps.append((starts[si] + voff + t, starts[si] + voff + t + d, c)); t += d
    # extend each caption until the next one if gap small
    out = []
    for i, (a, b, c) in enumerate(caps):
        if i + 1 < len(caps) and caps[i + 1][0] - b < 0.5: b = caps[i + 1][0]
        out.append((a, b, c))
    return out

_cc = {}
def caption_img(text):
    if text not in _cc:
        f = ImageFont.truetype(FD + "Poppins-SemiBold.ttf" if False else FD + "Poppins-Bold.ttf", 50)
        w = int(f.getlength(text) + 56); h = 86
        im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=(17, 17, 17, 235))
        d.text((w / 2, h / 2 + 2), text, font=f, fill=(255, 255, 255), anchor="mm")
        _cc[text] = im
    return _cc[text]

def draw_caption(fr, caps, t, cy=1555):
    for a, b, c in caps:
        if a <= t < b:
            im = caption_img(c); x = min(1, (t - a) / 0.12); s = 0.85 + 0.15 * x
            if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
            fr.alpha_composite(im, (540 - im.width // 2, cy - im.height // 2)); break

def endslate(t, emoji_fn, handle="@routesuretogo"):
    fr = Image.new("RGBA", (1080, 1920), (14, 16, 26, 255)); d = ImageDraw.Draw(fr)
    f = ImageFont.truetype(FD + "Poppins-Bold.ttf", 54)
    x = min(1, t / 0.35); c1 = 1.70158; s = 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
    w, h = 820, 130
    bar = Image.new("RGBA", (w + 16, h + 16)); bd = ImageDraw.Draw(bar)
    bd.rounded_rectangle((10, 10, w + 9, h + 9), 30, fill=(255, 90, 31))
    bd.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=(255, 255, 255), outline=(40, 88, 246), width=8)
    e = emoji_fn("🔍", 64); bar.alpha_composite(e, (36, (h - e.height) // 2))
    n = int(len(handle) * min(1, max(0, (t - 0.3) / 0.8)))
    bd.text((126, h / 2 + 2), handle[:n] + ("|" if int(t * 3) % 2 == 0 else ""), font=f, fill=(17, 17, 17), anchor="lm")
    s = max(0.01, s)
    if s != 1: bar = bar.resize((int(bar.width * s), int(bar.height * s)), Image.BILINEAR)
    fr.alpha_composite(bar, (540 - bar.width // 2, 880 - bar.height // 2))
    if t > 1.2:
        d.text((540, 1040), "Abonne-toi 🔔" if False else "Abonne-toi", font=ImageFont.truetype(FD + "Poppins-Bold.ttf", 64), fill=(255, 199, 26), anchor="mm")
    return fr

"""Tiny 2D animation engine for vertical story shorts (cairo -> ffmpeg)."""
import math
import os
import random
import subprocess
import wave

import cairo
import numpy as np

W, H, FPS = 1080, 1920, 30
FONT = "Inter"
PI = math.pi

# ----------------------------------------------------------------- math utils


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def prog(t, a, b):
    """0..1 progress of t across [a, b]."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp((t - a) / (b - a))


def smooth(x):
    return x * x * (3 - 2 * x)


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_in(x):
    return x ** 3


def ease_out_back(x, s=1.9):
    x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def bounce(x):
    """Damped bounce settling at 1."""
    if x >= 1:
        return 1.0
    return 1 - math.cos(x * PI * 3.5) * math.exp(-x * 5)


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(c1, c2, t):
    return tuple(lerp(a, b, t) for a, b in zip(c1, c2))


def hsv(h, s, v, a=1.0):
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return (r, g, b, a)


def blink_amt(t, period=3.3, phase=0.0, dur=0.16):
    p = (t + phase) % period
    if p < dur:
        return math.sin(p / dur * PI)
    return 0.0


# -------------------------------------------------------------- draw helpers


def fill(ctx, c):
    ctx.set_source_rgba(*c)
    ctx.fill()


def bg_gradient(ctx, stops):
    g = cairo.LinearGradient(0, 0, 0, H)
    for pos, c in stops:
        g.add_color_stop_rgba(pos, *c)
    ctx.set_source(g)
    ctx.paint()


def circle(ctx, x, y, r, c):
    ctx.new_path()
    ctx.arc(x, y, max(r, 0.01), 0, 2 * PI)
    fill(ctx, c)


def glow(ctx, x, y, r, c, strength=1.0):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], 0.55 * strength)
    g.add_color_stop_rgba(0.4, c[0], c[1], c[2], 0.22 * strength)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g)
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * PI)
    ctx.fill()


def rrect(ctx, x, y, w, h, r):
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -PI / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, PI / 2)
    ctx.arc(x + r, y + h - r, r, PI / 2, PI)
    ctx.arc(x + r, y + r, r, PI, 3 * PI / 2)
    ctx.close_path()


def vignette(ctx, strength=0.45):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, strength)
    ctx.set_source(g)
    ctx.paint()


INK = hexc("#1d1b2e")


def eyes(ctx, x, y, size, gap, look=(0.0, 0.0), blink=0.0, lid=0.0,
         pupil=0.52, sad=0.0, angry=0.0):
    """Two cartoon eyes. lid: 0..1 top lid droop (sleepy/smug).
    sad / angry tilt the lids."""
    for sx in (-1, 1):
        ex = x + sx * gap
        ctx.save()
        ctx.translate(ex, y)
        ctx.scale(1, max(0.06, 1 - blink))
        # white
        ctx.new_path()
        ctx.arc(0, 0, size, 0, 2 * PI)
        ctx.set_source_rgba(1, 1, 1, 1)
        ctx.fill_preserve()
        ctx.set_line_width(size * 0.14)
        ctx.set_source_rgba(*INK)
        ctx.stroke()
        # pupil (clipped to eye)
        ctx.save()
        ctx.arc(0, 0, size * 0.93, 0, 2 * PI)
        ctx.clip()
        px, py = look[0] * size * 0.38, look[1] * size * 0.38
        circle(ctx, px, py, size * pupil, INK)
        circle(ctx, px + size * 0.17, py - size * 0.19, size * 0.15, (1, 1, 1, 1))
        # lids
        tilt = (sad - angry) * sx * 0.35
        if lid > 0 or sad > 0 or angry > 0:
            top = -size * 1.1 + size * 1.1 * max(lid, 0.35 * (sad + angry))
            ctx.new_path()
            ctx.move_to(-size * 1.2, -size * 1.3)
            ctx.line_to(size * 1.2, -size * 1.3)
            ctx.line_to(size * 1.2, top - tilt * size * 1.2 * -1)
            ctx.line_to(-size * 1.2, top + tilt * size * 1.2 * -1)
            ctx.close_path()
            ctx.set_source_rgba(*ctx_lid_color[0])
            ctx.fill()
            ctx.new_path()
            ctx.move_to(-size * 1.2, top + tilt * size * 1.2 * -1)
            ctx.line_to(size * 1.2, top - tilt * size * 1.2 * -1)
            ctx.set_line_width(size * 0.14)
            ctx.set_source_rgba(*INK)
            ctx.stroke()
        ctx.restore()
        ctx.restore()


# lid colour is set by the character drawing code before calling eyes()
ctx_lid_color = [hexc("#7fd1ff")]


def set_lid_color(c):
    ctx_lid_color[0] = c


def mouth(ctx, x, y, w, curve, lw=10, c=INK, open_=0.0):
    """curve>0 smile, <0 frown. open_ >0 draws an open oval mouth."""
    if open_ > 0.02:
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(w * 0.55, w * 0.55 * open_ + 2)
        ctx.new_path()
        ctx.arc(0, 0, 1, 0, 2 * PI)
        ctx.restore()
        ctx.set_source_rgba(*mix(INK, hexc("#5a1f2e"), 0.5))
        ctx.fill_preserve()
        ctx.set_line_width(lw * 0.8)
        ctx.set_source_rgba(*c)
        ctx.stroke()
        return
    ctx.new_path()
    ctx.move_to(x - w, y)
    ctx.curve_to(x - w / 2, y + curve, x + w / 2, y + curve, x + w, y)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(lw)
    ctx.set_source_rgba(*c)
    ctx.stroke()


def blush(ctx, x, y, gap, r, a=0.35):
    for sx in (-1, 1):
        ctx.save()
        ctx.translate(x + sx * gap, y)
        ctx.scale(1, 0.6)
        circle(ctx, 0, 0, r, (1, 0.45, 0.55, a))
        ctx.restore()


def blob_path(ctx, x, y, r, t, wob=0.035, sq=0.0):
    n = 72
    ctx.new_path()
    for i in range(n + 1):
        a = 2 * PI * i / n
        rr = r * (1 + wob * math.sin(3 * a + t * 3.1) + wob * 0.6 * math.sin(5 * a - t * 2.3))
        px = x + math.cos(a) * rr * (1 + sq)
        py = y + math.sin(a) * rr * (1 - sq)
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()


def drop_path(ctx, x, y, r, stretch=1.0):
    """Teardrop: round bottom centred at (x, y), tip upwards."""
    tip = y - 2.1 * r * stretch
    ctx.new_path()
    ctx.move_to(x, tip)
    ctx.curve_to(x + 0.3 * r, y - 1.4 * r * stretch, x + r, y - 0.95 * r, x + r, y)
    ctx.arc(x, y, r, 0, PI)
    ctx.curve_to(x - r, y - 0.95 * r, x - 0.3 * r, y - 1.4 * r * stretch, x, tip)
    ctx.close_path()


def outline_fill(ctx, c, lw=8, ink=INK):
    ctx.set_source_rgba(*c)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*ink)
    ctx.stroke()


def cloud(ctx, x, y, s, c=(1, 1, 1, 1), shade=None):
    puffs = [(-1.0, 0.15, 0.55), (-0.45, -0.25, 0.75), (0.25, -0.38, 0.85),
             (0.95, 0.0, 0.6), (0.0, 0.25, 0.7), (-0.6, 0.3, 0.5), (0.6, 0.3, 0.55)]
    if shade:
        for px, py, pr in puffs:
            circle(ctx, x + px * s, y + py * s + s * 0.12, pr * s, shade)
    for px, py, pr in puffs:
        circle(ctx, x + px * s, y + py * s, pr * s, c)


def star(ctx, x, y, r, c, points=4):
    ctx.new_path()
    for i in range(points * 2 + 1):
        a = -PI / 2 + i * PI / points
        rr = r if i % 2 == 0 else r * 0.32
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()
    fill(ctx, c)


# ------------------------------------------------------------------ captions


def _layout(ctx, words, maxw, space):
    lines, cur, curw = [], [], 0
    for wd in words:
        w = ctx.text_extents(wd[0]).x_advance
        if cur and curw + space + w > maxw:
            lines.append((cur, curw))
            cur, curw = [], 0
        cur.append((wd, w))
        curw += (space if len(cur) > 1 else 0) + w
    if cur:
        lines.append((cur, curw))
    return lines


def caption(ctx, text, lt, dur, y=430, size=86, color=(1, 1, 1, 1),
            hl=hexc("#ffd23f"), stagger=0.085, maxw=900):
    """Word-by-word pop caption. Wrap a word in *stars* to highlight it."""
    ctx.save()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    words = []
    for raw in text.split():
        star_ = raw.startswith("*") or raw.endswith("*") or raw.rstrip(".,!?").endswith("*")
        clean = raw.replace("*", "")
        words.append((clean, star_))
    space = ctx.text_extents("a a").x_advance - ctx.text_extents("aa").x_advance
    lines = _layout(ctx, words, maxw, space)
    lh = size * 1.18
    fade = 1 - prog(lt, dur - 0.18, dur)
    y0 = y - (len(lines) - 1) * lh / 2
    idx = 0
    for li, (ln, lw) in enumerate(lines):
        x = W / 2 - lw / 2
        by = y0 + li * lh
        for (wd, is_hl), w in ln:
            p = prog(lt, idx * stagger, idx * stagger + 0.28)
            idx += 1
            if p > 0:
                sc = ease_out_back(p)
                ctx.save()
                ctx.translate(x + w / 2, by - size * 0.33)
                ctx.scale(sc, sc)
                ctx.rotate((1 - p) * -0.25)
                ctx.translate(-w / 2, size * 0.33)
                ctx.new_path()
                ctx.move_to(0, 0)
                ctx.text_path(wd)
                ctx.set_line_join(cairo.LINE_JOIN_ROUND)
                # soft shadow
                ctx.save()
                ctx.translate(0, size * 0.07)
                ctx.set_source_rgba(0, 0, 0, 0.35 * fade)
                ctx.set_line_width(size * 0.24)
                ctx.stroke_preserve()
                ctx.restore()
                ctx.set_source_rgba(*INK[:3], fade)
                ctx.set_line_width(size * 0.19)
                ctx.stroke_preserve()
                c = hl if is_hl else color
                ctx.set_source_rgba(c[0], c[1], c[2], c[3] * fade)
                ctx.fill()
                ctx.restore()
            x += w + space
    ctx.restore()


def captions(ctx, t, caps, **kw):
    for c in caps:
        s, e, text = c[0], c[1], c[2]
        extra = c[3] if len(c) > 3 else {}
        if s <= t < e:
            opts = dict(kw)
            opts.update(extra)
            caption(ctx, text, t - s, e - s, **opts)


def text_center(ctx, text, x, y, size, c, ink=INK, lw_ratio=0.16, bold=True):
    ctx.save()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    ctx.new_path()
    ctx.move_to(x - ext.x_advance / 2, y + size * 0.35)
    ctx.text_path(text)
    if ink is not None:
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(size * lw_ratio)
        ctx.set_source_rgba(*ink)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*c)
    ctx.fill()
    ctx.restore()


# --------------------------------------------------------------------- audio

SR = 44100


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def pluck(f, dur=0.9, bright=1.0):
    t = _t(dur)
    s = (np.sin(2 * PI * f * t) * np.exp(-t * 4.5)
         + 0.35 * bright * np.sin(2 * PI * 2 * f * t) * np.exp(-t * 7)
         + 0.12 * bright * np.sin(2 * PI * 3 * f * t) * np.exp(-t * 10))
    a = np.minimum(1, t / 0.004)
    return s * a


def bell(f, dur=1.6):
    t = _t(dur)
    s = (np.sin(2 * PI * f * t) * np.exp(-t * 2.5)
         + 0.4 * np.sin(2 * PI * f * 2.76 * t) * np.exp(-t * 5)
         + 0.2 * np.sin(2 * PI * f * 5.4 * t) * np.exp(-t * 8))
    return s * np.minimum(1, t / 0.002)


def pizz(f, dur=0.35):
    t = _t(dur)
    s = np.sin(2 * PI * f * t) + 0.5 * np.sin(2 * PI * 2 * f * t) + 0.25 * np.sin(2 * PI * 3 * f * t)
    return s * np.exp(-t * 14) * np.minimum(1, t / 0.003)


def pad(f, dur):
    t = _t(dur)
    s = sum(np.sin(2 * PI * f * d * t + ph) for d, ph in ((1, 0), (1.004, 1.1), (0.996, 2.3)))
    s = s / 3 + 0.25 * np.sin(2 * PI * 2 * f * t)
    env = np.minimum(1, t / 0.7) * np.minimum(1, (dur - t) / 0.8)
    return s * np.clip(env, 0, 1)


def bassnote(f, dur):
    t = _t(dur)
    s = np.sin(2 * PI * f * t) + 0.25 * np.sin(2 * PI * 2 * f * t)
    env = np.minimum(1, t / 0.01) * np.exp(-t * 1.5)
    return s * env


def noise(dur, seed=0):
    return np.random.default_rng(seed).uniform(-1, 1, int(dur * SR))


def lowpass_sweep(x, f0, f1):
    """One-pole low-pass with exponentially swept cutoff."""
    n = len(x)
    fc = f0 * (f1 / f0) ** (np.arange(n) / max(n - 1, 1))
    a = 1 - np.exp(-2 * PI * fc / SR)
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def sweep(f0, f1, dur, decay=6.0, wave_="sine", vib=0.0, vibf=0.0):
    t = _t(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    if vib:
        f = f * (1 + vib * np.sin(2 * PI * vibf * t))
    ph = 2 * PI * np.cumsum(f) / SR
    s = np.sin(ph)
    if wave_ == "tri":
        s = 2 / PI * np.arcsin(s)
    return s * np.exp(-t * decay) * np.minimum(1, t / 0.003)


SFX = {
    "pop": lambda: sweep(900, 250, 0.12, 25),
    "drip": lambda: sweep(700, 1900, 0.09, 30) * 0.9,
    "splash": lambda: lowpass_sweep(noise(0.45, 3), 6000, 600) * np.exp(-_t(0.45) * 8) * 1.2,
    "whoosh": lambda: lowpass_sweep(noise(0.9, 1), 300, 4000)
    * np.sin(PI * np.linspace(0, 1, int(0.9 * SR))) ** 2 * 1.6,
    "whoosh_up": lambda: lowpass_sweep(noise(1.2, 2), 4000, 300)
    * np.sin(PI * np.linspace(0, 1, int(1.2 * SR))) ** 2 * 1.4,
    "boing": lambda: sweep(180, 120, 0.6, 5, vib=0.25, vibf=18),
    "shrink": lambda: sweep(1200, 300, 0.5, 3, "tri"),
    "grow": lambda: sweep(150, 700, 0.6, 2, "tri"),
    "click": lambda: lowpass_sweep(noise(0.03, 4), 5000, 2000) * np.exp(-_t(0.03) * 120) * 2,
    "thud": lambda: sweep(90, 40, 0.6, 6) * 1.6,
    "hop": lambda: sweep(300, 600, 0.1, 25) * 0.6,
    "flip": lambda: lowpass_sweep(noise(0.25, 7), 800, 5000) * np.exp(-_t(0.25) * 12) * 1.3,
    "rumble": lambda: lowpass_sweep(noise(1.2, 9), 120, 200) * np.sin(PI * np.linspace(0, 1, int(1.2 * SR))) * 3,
}


def sparkle(notes=(84, 88, 91, 96), step=0.06):
    out = np.zeros(int((len(notes) * step + 1.0) * SR))
    for i, n in enumerate(notes):
        b = bell(midi(n), 1.0) * 0.5
        s = int(i * step * SR)
        out[s:s + len(b)] += b
    return out


SFX["sparkle"] = sparkle
SFX["chime"] = lambda: sparkle((79, 83, 86, 91), 0.09)
SFX["magic"] = lambda: sparkle((72, 76, 79, 84, 88, 91, 96), 0.05)


class Mix:
    def __init__(self, dur):
        self.dur = dur
        self.music = np.zeros((int(dur * SR) + SR * 3, 2))
        self.fx = np.zeros_like(self.music)

    def _add(self, buf, sig, t, gain, pan):
        s = int(t * SR)
        if s >= len(buf):
            return
        e = min(len(buf), s + len(sig))
        sig = sig[: e - s] * gain
        buf[s:e, 0] += sig * math.cos((pan + 1) * PI / 4)
        buf[s:e, 1] += sig * math.sin((pan + 1) * PI / 4)

    def note(self, sig, t, gain=0.2, pan=0.0):
        self._add(self.music, sig, t, gain, pan)

    def sfx(self, name, t, gain=0.5, pan=0.0):
        self._add(self.fx, SFX[name](), t, gain, pan)

    def mute_music(self, a, b, fade=0.05):
        n = len(self.music)
        tt = np.arange(n) / SR
        g = np.ones(n)
        inside = (tt >= a) & (tt < b)
        g[inside] = 0
        fi = (tt >= a - fade) & (tt < a)
        g[fi] = (a - tt[fi]) / fade
        fo = (tt >= b) & (tt < b + fade * 4)
        g[fo] = (tt[fo] - b) / (fade * 4)
        self.music *= g[:, None]

    def write(self, path, reverb=0.25):
        out = self.music.copy()
        if reverb:
            ir_len = int(1.8 * SR)
            ir = np.random.default_rng(11).normal(0, 1, (ir_len, 2)) * np.exp(-np.arange(ir_len) / SR * 3.2)[:, None]
            ir *= 0.02
            n = len(out) + ir_len
            nfft = 1 << (n - 1).bit_length()
            for ch in range(2):
                wet = np.fft.irfft(np.fft.rfft(out[:, ch], nfft) * np.fft.rfft(ir[:, ch], nfft), nfft)[: len(out)]
                out[:, ch] = out[:, ch] + wet * reverb
        out = out + self.fx
        out = out[: int(self.dur * SR)]
        # fade in/out
        f = int(0.03 * SR)
        out[:f] *= np.linspace(0, 1, f)[:, None]
        f = int(0.6 * SR)
        out[-f:] *= np.linspace(1, 0, f)[:, None]
        out = np.tanh(out / max(1e-9, np.abs(out).max()) * 1.3) * 0.9
        data = (out * 32767).astype("<i2")
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(data.tobytes())


def music_bed(m, dur, chords, bpm, beats_per_chord=4, voice="pluck", arp=(0, 1, 2, 3, 2, 1, 0, 1),
              gain=0.16, pad_gain=0.07, bass_gain=0.22, step=0.5, start=0.0, end=None, octave=12):
    beat = 60.0 / bpm
    end = dur if end is None else end
    t, ci = start, 0
    inst = {"pluck": pluck, "bell": bell, "pizz": pizz}[voice]
    while t < end:
        ch = chords[ci % len(chords)]
        clen = beats_per_chord * beat
        if pad_gain:
            for n in ch:
                m.note(pad(midi(n), min(clen + 0.6, end - t + 0.6)), t, pad_gain, pan=random.uniform(-0.4, 0.4))
        if bass_gain:
            m.note(bassnote(midi(ch[0] - 12), clen), t, bass_gain)
            if voice == "pizz":
                m.note(bassnote(midi(ch[0] - 12), beat), t + 2 * beat, bass_gain * 0.8)
        k = 0
        tt = t
        while tt < t + clen - 1e-6 and tt < end:
            idx = arp[k % len(arp)]
            n = ch[idx % len(ch)] + octave * (idx // len(ch))
            m.note(inst(midi(n + octave)), tt, gain * (1.0 if k % 2 == 0 else 0.75),
                   pan=0.3 * math.sin(k * 1.3))
            k += 1
            tt += step * beat
        t += clen
        ci += 1


# -------------------------------------------------------------------- render


def render(path, duration, draw, mix_fn, crf=19, preview_frames=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    wav = path[:-4] + ".wav"
    random.seed(1)
    m = Mix(duration)
    mix_fn(m)
    m.write(wav)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(duration * FPS)
    for i in range(n):
        t = i / FPS
        ctx = cairo.Context(surf)
        draw(ctx, t)
        surf.flush()
        p.stdin.write(surf.get_data())
    p.stdin.close()
    p.wait()
    os.remove(wav)


def still(path, draw, t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    draw(ctx, t)
    surf.write_to_png(path)

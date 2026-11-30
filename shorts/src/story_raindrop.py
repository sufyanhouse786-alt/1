"""Short #1 - "Drip": the smallest raindrop who fell from home."""
import math
import random

from engine import *

DUR = 39.0
DROP = hexc("#7fd1ff")
DROP_D = hexc("#3fa6e8")

rng = random.Random(4)
BG_CLOUDS = [(rng.uniform(-100, 1180), rng.uniform(0, 1), rng.uniform(0.5, 1.3), rng.uniform(0.8, 1.6))
             for _ in range(9)]
STREAKS = [(rng.uniform(40, 1040), rng.uniform(0, 1), rng.uniform(120, 300)) for _ in range(26)]
PARTS = [(rng.uniform(-1, 1), rng.uniform(0.4, 1.0), rng.uniform(6, 14)) for _ in range(14)]
VAPOR = [(rng.uniform(-60, 60), rng.uniform(0, 1), rng.uniform(5, 13)) for _ in range(30)]

CAPS = [
    (0.3, 4.9, "Drip was the *smallest* raindrop in the cloud."),
    (5.0, 9.0, "One day... the cloud *let go.*"),
    (9.0, 14.0, "All Drip wanted was to go back *home.*"),
    (14.2, 17.0, "But Drip landed far, *far* below."),
    (17.0, 19.6, "Lost. Alone. Next to a *dying* flower."),
    (19.6, 21.9, "But then..."),
    (21.9, 24.4, "the thirsty flower *bloomed!*"),
    (24.4, 27.0, "And the sun came out."),
    (27.0, 30.6, "Drip rose up... and up... and *UP.*"),
    (30.6, 34.0, "Drip was *home* again."),
]


def drip_char(ctx, x, y, r, t, look=(0, 0), stretch=1.0, sad=0.0, happy=0.0, alpha=1.0, wide=0.0, glow_=0.0):
    ctx.save()
    if glow_:
        glow(ctx, x, y - r * 0.5, r * 4, hexc("#fff3b0"), glow_)
    ctx.push_group()
    drop_path(ctx, x, y, r, stretch)
    outline_fill(ctx, DROP, lw=r * 0.12, ink=hexc("#1b4f80"))
    # shine
    ctx.save()
    ctx.translate(x - r * 0.45, y - r * 0.55)
    ctx.rotate(-0.5)
    ctx.scale(1, 1.8)
    circle(ctx, 0, 0, r * 0.13, (1, 1, 1, 0.8))
    ctx.restore()
    set_lid_color(DROP)
    b = blink_amt(t, 2.9, 0.4)
    es = r * 0.26 * (1 + 0.25 * wide)
    eyes(ctx, x, y - r * 0.12, es, r * 0.36, look=look, blink=b, sad=sad, pupil=0.5 + 0.08 * wide)
    blush(ctx, x, y + r * 0.22, r * 0.62, r * 0.17, 0.4 + 0.3 * happy)
    if wide > 0.5:
        mouth(ctx, x, y + r * 0.45, r * 0.2, 0, lw=r * 0.08, open_=0.8)
    else:
        curve = r * (0.25 * (1 - sad) - 0.3 * sad + 0.2 * happy)
        mouth(ctx, x, y + r * 0.42, r * 0.2 + r * 0.08 * happy, curve, lw=r * 0.08)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def home_cloud(ctx, x, y, t, s=380, smile=0.0, squeeze=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1 + squeeze * 0.06, 1 - squeeze * 0.06)
    cloud(ctx, 0, 0, s, (1, 1, 1, 1), shade=hexc("#c9dcf2"))
    set_lid_color((1, 1, 1, 1))
    b = blink_amt(t, 4.1, 1.0)
    eyes(ctx, 0, -s * 0.05, s * 0.09, s * 0.22, blink=b, lid=0.45 - 0.45 * smile, look=(0, 0.4))
    blush(ctx, 0, s * 0.13, s * 0.36, s * 0.07, 0.3)
    mouth(ctx, 0, s * 0.12, s * 0.08 + s * 0.04 * smile, s * (0.05 + 0.1 * smile), lw=s * 0.025)
    ctx.restore()


def cloud_mates(ctx, x, y, t, cheer=0.0, k=380 / 330):
    for i, (dx, dy, r, ph) in enumerate([(-225, 330, 78, 0.0), (225, 325, 82, 1.4), (-410, 270, 64, 2.1),
                                          (410, 270, 64, 0.7)]):
        dx, dy, r = dx * k, dy * k, r * k
        hop = abs(math.sin(t * 7 + ph)) * 30 * cheer
        bob = math.sin(t * 2 + ph) * 5
        drop_path(ctx, x + dx, y + dy + bob - hop, r)
        outline_fill(ctx, mix(DROP, (1, 1, 1, 1), 0.25), lw=6, ink=hexc("#1b4f80"))
        set_lid_color(mix(DROP, (1, 1, 1, 1), 0.25))
        if cheer > 0.2:
            eyes(ctx, x + dx, y + dy + bob - hop - r * 0.15, r * 0.22, r * 0.34, blink=blink_amt(t, 3, ph))
            mouth(ctx, x + dx, y + dy + bob - hop + r * 0.35, r * 0.18, 0, lw=5, open_=0.7)
        else:
            # sleeping
            for sx in (-1, 1):
                mouth(ctx, x + dx + sx * r * 0.34, y + dy + bob - r * 0.15, r * 0.13, r * 0.12, lw=5)


def flower(ctx, x, ground, t, wilt=1.0, bloom=0.0, k=1.55):
    ctx.save()
    ctx.translate(x, ground)
    ctx.scale(k, k)
    tx, ty = _flower(ctx, 0, 0, t, wilt, bloom)
    ctx.restore()
    return x + tx * k, ground + ty * k


def _flower(ctx, x, ground, t, wilt=1.0, bloom=0.0):
    """wilt 1 = drooping & brown, 0 = upright. bloom grows the petals."""
    stem_h = 280
    head_ang = wilt * 1.9
    tipx = x + math.sin(head_ang) * stem_h * 0.45
    tipy = ground - stem_h + (1 - math.cos(head_ang)) * stem_h * 0.32
    green = mix(hexc("#58c46b"), hexc("#9a8b4a"), wilt * 0.8)
    ctx.new_path()
    ctx.move_to(x, ground)
    ctx.curve_to(x, ground - stem_h * 0.6, x, ground - stem_h * 0.9, tipx, tipy)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(26)
    ctx.set_source_rgba(*INK)
    ctx.stroke_preserve()
    ctx.set_line_width(16)
    ctx.set_source_rgba(*green)
    ctx.stroke()
    # leaves
    for sx, hy in ((-1, 0.35), (1, 0.55)):
        ctx.save()
        ctx.translate(x, ground - stem_h * hy)
        ctx.rotate(sx * (0.9 + wilt * 0.6))
        ctx.scale(1, 0.45)
        ctx.new_path()
        ctx.arc(0, -55, 55, 0, 2 * PI)
        outline_fill(ctx, green, lw=10)
        ctx.restore()
    # head
    ctx.save()
    ctx.translate(tipx, tipy)
    ctx.rotate(head_ang)
    petal = mix(hexc("#ff7eb6"), hexc("#a58a6a"), wilt * 0.85)
    n = 8
    pr = 38 + 28 * bloom
    for i in range(n):
        a = i * 2 * PI / n + t * 0.15 * bloom
        ctx.save()
        ctx.rotate(a)
        ctx.translate(0, -(40 + 22 * bloom))
        ctx.scale(0.65, 1)
        ctx.new_path()
        ctx.arc(0, 0, pr * (0.7 + 0.3 * (1 - wilt)), 0, 2 * PI)
        outline_fill(ctx, petal, lw=9)
        ctx.restore()
    ctx.new_path()
    ctx.arc(0, 0, 42, 0, 2 * PI)
    outline_fill(ctx, mix(hexc("#ffd23f"), hexc("#8c7a3e"), wilt * 0.8), lw=9)
    # face
    set_lid_color(mix(hexc("#ffd23f"), hexc("#8c7a3e"), wilt * 0.8))
    eyes(ctx, 0, -6, 9, 15, blink=blink_amt(t, 3.4, 2.0), lid=0.6 * wilt)
    mouth(ctx, 0, 14, 10, 10 * (1 - 2 * wilt), lw=5)
    ctx.restore()
    return tipx, tipy


def ground_layer(ctx, gy, t):
    ctx.new_path()
    ctx.move_to(-20, gy + 60)
    ctx.curve_to(300, gy - 40, 700, gy - 30, 1100, gy + 50)
    ctx.line_to(1100, gy + 900)
    ctx.line_to(-20, gy + 900)
    ctx.close_path()
    outline_fill(ctx, hexc("#6fcf7f"), lw=10)
    ctx.new_path()
    ctx.move_to(-20, gy + 200)
    ctx.curve_to(400, gy + 120, 800, gy + 160, 1100, gy + 230)
    ctx.line_to(1100, gy + 900)
    ctx.line_to(-20, gy + 900)
    ctx.close_path()
    fill(ctx, hexc("#4fb565"))
    for i in range(14):
        gx = 40 + i * 80
        gyy = gy + 30 + 25 * math.sin(i * 1.7)
        ctx.new_path()
        ctx.move_to(gx - 10, gyy + 20)
        ctx.line_to(gx, gyy - 10 - 6 * math.sin(t * 2 + i))
        ctx.line_to(gx + 10, gyy + 20)
        fill(ctx, hexc("#3e9d55"))


def sun(ctx, x, y, r, t, a=1.0):
    glow(ctx, x, y, r * 4, hexc("#ffcf5a"), a)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(t * 0.3)
    for i in range(12):
        ctx.save()
        ctx.rotate(i * PI / 6)
        rrect(ctx, -10, -r * 1.6, 20, r * 0.42, 10)
        fill(ctx, hexc("#ffb43a", a))
        ctx.restore()
    ctx.restore()
    circle(ctx, x, y, r, hexc("#ffd84d", a))
    set_lid_color(hexc("#ffd84d"))
    eyes(ctx, x, y - r * 0.1, r * 0.16, r * 0.3, blink=blink_amt(t, 3.0, 0.2), lid=0.3)
    mouth(ctx, x, y + r * 0.3, r * 0.22, r * 0.2, lw=7)


def draw(ctx, t):
    # sky colour: day blue -> deeper while falling -> golden when the sun rises
    fall = prog(t, 6, 14)
    gold = prog(t, 24.4, 27)
    up = prog(t, 27, 31)
    top = mix(mix(hexc("#5fb7ff"), hexc("#3a6fd8"), fall * (1 - up)), hexc("#ff9a6b"), gold * (1 - up))
    bot = mix(mix(hexc("#cdeeff"), hexc("#a8d8ff"), fall), hexc("#ffe2a8"), gold * (1 - up * 0.5))
    bg_gradient(ctx, [(0, top), (1, bot)])

    # --- background parallax clouds (always drifting; scroll while falling/rising)
    scroll = 0.0
    if 6 <= t < 15.2:
        scroll = (t - 6) ** 1.4 * 260
    elif t >= 15.2:
        scroll = 9.2 ** 1.4 * 260
    if t >= 27:
        scroll -= (t - 27) ** 1.3 * 380
    for bx, by, bs, sp in BG_CLOUDS:
        yy = (by * 2600 - scroll * sp * 0.6) % 2600 - 350
        xx = bx + math.sin(t * 0.2 + by * 6) * 20
        cloud(ctx, xx, yy, 70 * bs, (1, 1, 1, 0.55))

    # --- speed streaks while falling / rising
    streak_a = prog(t, 6.2, 7) * (1 - prog(t, 14.2, 15)) + prog(t, 27, 27.6) * (1 - prog(t, 30.4, 31))
    if streak_a > 0:
        dirn = 1 if t < 20 else -1
        for sx, sy, ln in STREAKS:
            yy = (sy * 2400 - t * 2600 * dirn) % 2400 - 200
            ctx.new_path()
            ctx.move_to(sx, yy)
            ctx.line_to(sx, yy + ln)
            ctx.set_line_width(5)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(1, 1, 1, 0.45 * streak_a)
            ctx.stroke()

    # --- ground + flower + sun (with vertical offset)
    g_in = ease_out(prog(t, 13.6, 15.0))
    g_out = ease_in(prog(t, 27.0, 30.0))
    gy = lerp(H + 450, 1520, g_in) + g_out * 1500
    flower_tip = None
    if gy < H + 400:
        if t >= 24.2:
            sy = lerp(gy + 100, gy - 860, ease_out(prog(t, 24.2, 26.5)))
            sun(ctx, 820, sy, 120, t)
        ground_layer(ctx, gy, t)
        wilt = 1 - smooth(prog(t, 20.3, 22.3))
        bloom = ease_out_back(prog(t, 21.6, 22.6)) if t > 21.6 else 0.0
        flower_tip = flower(ctx, 340, gy + 20, t, wilt=wilt, bloom=bloom)
        if t >= 21.6:
            for i in range(8):
                p = prog(t, 21.6 + i * 0.05, 22.8 + i * 0.05)
                if 0 < p < 1:
                    a = i * PI / 4
                    star(ctx, flower_tip[0] + math.cos(a) * (60 + 140 * p), flower_tip[1] + math.sin(a) * (60 + 140 * p),
                         18 * (1 - p) + 4, hexc("#fff6a8", 1 - p))

    # --- home cloud
    if t < 8.2:
        shake = math.sin(t * 60) * 10 * (prog(t, 5.0, 5.3) * (1 - prog(t, 5.8, 6.0)))
        cy = 820 - ease_in(prog(t, 6.0, 8.2)) * 1600 + math.sin(t * 1.5) * 10
        home_cloud(ctx, 540 + shake, cy, t)
        cloud_mates(ctx, 540 + shake, cy, t)
    elif t >= 29.5:
        cy = lerp(-500, 700, ease_out(prog(t, 29.5, 31.3))) + math.sin(t * 1.5) * 10
        cheer = prog(t, 31.5, 32)
        sq = math.sin(prog(t, 31.3, 32.0) * PI) if t < 32.0 else 0
        home_cloud(ctx, 540, cy, t, smile=prog(t, 31.0, 31.6), squeeze=sq)
        cloud_mates(ctx, 540, cy, t, cheer=cheer)

    # --- Drip
    r = 78
    if t < 6.0:
        x = 540 + math.sin(t * 1.6) * 14
        y = 820 + 395 + math.sin(t * 1.5) * 10
        look = (0.3 * math.sin(t * 0.8), 0.2) if t < 3.2 else (0, 0.6)
        wide = prog(t, 5.1, 5.3)
        drip_char(ctx, x, y, r, t, look=look, wide=wide)
    elif t < 15.2:
        land = prog(t, 14.0, 15.2)
        x = 540
        y0 = 1120 + math.sin(t * 3) * 12
        if flower_tip is not None:
            x = lerp(540, 730, ease_in(land))
            y0 = lerp(y0, gy - 25 - r, ease_in(land))
        y = lerp(820 + 395, y0, ease_out(prog(t, 6.0, 7.0)))
        st = 1 + 0.35 * prog(t, 6.0, 6.6)
        drip_char(ctx, x, y, r, t, look=(0, -0.9), stretch=st, wide=1.0 if t < 9 else 0.0,
                  sad=prog(t, 9.5, 11))
    elif t < 27.0:
        tx, ty = 730, gy - 25 - r
        imp = prog(t, 15.2, 15.6)
        sq = math.sin(imp * PI) * 0.3
        # gives water at 19.8 -> shrinks slightly and glows
        give = prog(t, 19.8, 20.6)
        rr = r * (1 - 0.12 * give)
        float_ = ease_in_out_up(prog(t, 25.8, 27.0))
        sad = 1 - prog(t, 21.9, 22.4)
        happy = prog(t, 21.9, 22.4)
        x = lerp(tx, 540, float_)
        y = lerp(ty, 1050, float_)
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(1 + sq, 1 - sq)
        ctx.translate(-x, -y)
        look = (-0.8, 0.1) if t < 21.5 else ((0.5, -0.6) if t > 24.4 else (0.2, 0.3))
        drip_char(ctx, x, y, rr, t, look=look, sad=sad, happy=happy,
                  glow_=prog(t, 25.0, 26.0), wide=1.0 if 15.2 < t < 15.9 else 0.0)
        ctx.restore()
        # splash particles
        if 15.2 <= t < 16.2:
            p = prog(t, 15.2, 16.2)
            for dx, up_, rad in PARTS:
                px = tx + dx * 160 * p
                py = ty - 20 - up_ * 220 * math.sin(p * PI) + 120 * p * p
                circle(ctx, px, py, rad * (1 - p * 0.6), mix(DROP, (1, 1, 1, 1), 0.3))
        # water flowing into the flower
        if 19.8 <= t < 21.4:
            p = prog(t, 19.8, 21.4)
            for k in range(5):
                q = (p * 1.4 - k * 0.1)
                if 0 < q < 1:
                    circle(ctx, lerp(x - 50, 340, q), lerp(y + 40, gy - 10, q) - math.sin(q * PI) * 120, 16, mix(DROP, (1, 1, 1, 1), 0.2))
        vapor(ctx, x, y, t, prog(t, 25.0, 26.0))
    else:
        rise = prog(t, 27.0, 31.3)
        y = lerp(1050, 700 + 395 + math.sin(t * 1.5) * 10, ease_in_out_up(rise))
        if t >= 31.3:
            y = 700 + 395 + math.sin(t * 1.5) * 10
        hop = abs(math.sin((t - 31.5) * 7)) * 30 * prog(t, 31.5, 32) if t > 31.5 else 0
        vapor(ctx, 540, y, t, 1 - prog(t, 30.5, 31.5))
        drip_char(ctx, 540, y - hop, r * 0.88, t, look=(0, -0.6) if t < 31 else (0, 0.2),
                  happy=1.0, glow_=1 - prog(t, 30.5, 31.5))

    vignette(ctx, 0.3)

    # --- ending card
    if t >= 34.0:
        a = prog(t, 34.0, 34.6)
        ctx.set_source_rgba(0.05, 0.07, 0.16, 0.8 * a)
        ctx.paint()
        caption(ctx, "Sometimes falling is how you help something *grow.*", t - 34.0, 5.4, y=820, size=92)
        if t >= 36.2:
            caption(ctx, "follow for more tiny stories", t - 36.2, 3.2, y=1180, size=52,
                    color=hexc("#cfe8ff"))
    captions(ctx, t, CAPS)


def ease_in_out_up(x):
    return smooth(x)


def vapor(ctx, x, y, t, a):
    if a <= 0:
        return
    for dx, ph, rad in VAPOR:
        q = (t * 0.7 + ph) % 1.0
        circle(ctx, x + dx * (1 + q), y + 60 + q * 260, rad * (1 - q), (1, 1, 1, 0.55 * a * (1 - q)))
        if int(ph * 10) % 3 == 0:
            star(ctx, x + dx * 1.6, y + 40 + q * 200, 10 * (1 - q), hexc("#fff6a8", a * (1 - q)))


def sound(m):
    # warm C major: C  G/B  Am  F  (with a sadder dip while lost)
    chords = [[60, 64, 67, 72], [59, 62, 67, 71], [57, 60, 64, 69], [53, 57, 60, 65]]
    music_bed(m, DUR, chords, bpm=84, beats_per_chord=4, voice="pluck", gain=0.15,
              arp=(0, 2, 1, 3, 2, 1), step=0.5)
    m.sfx("rumble", 4.9, 0.5)
    m.sfx("whoosh", 5.9, 0.6)
    m.sfx("whoosh", 9.5, 0.3, pan=-0.3)
    m.sfx("drip", 15.2, 0.6)
    m.sfx("splash", 15.2, 0.4)
    m.sfx("drip", 19.9, 0.35)
    m.sfx("drip", 20.3, 0.3)
    m.sfx("magic", 21.6, 0.6)
    m.sfx("chime", 24.6, 0.35)
    m.sfx("whoosh_up", 26.6, 0.5)
    m.sfx("sparkle", 28.0, 0.3)
    m.sfx("pop", 31.3, 0.5)
    m.sfx("chime", 31.4, 0.5)
    m.sfx("magic", 34.0, 0.4)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in [2, 7, 11, 16, 18, 22.5, 25.5, 29, 32, 36]:
            still(f"/tmp/claude-0/-home-user-1/02459b8e-36e0-5020-97d2-2ae484033466/scratchpad/drip_{tt}.png", draw, tt)
    else:
        render("../output/01_drip_the_raindrop.mp4", DUR, draw, sound)

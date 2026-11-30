"""Short #2 - "DO NOT PRESS": a blob, a button, and bad decisions."""
import math

from engine import *

DUR = 31.0
GROUND = 1480
BTN_X = 640
BLOOP = hexc("#7ee08a")
NEWBIE = hexc("#ff9ec7")

CAPS = [
    (0.2, 3.0, "Bloop found a *button.*"),
    (3.0, 6.0, "It said *DO NOT PRESS.*"),
    (6.0, 7.2, "So obviously..."),
    (7.2, 9.6, "Bloop *pressed* it."),
    (9.6, 12.6, "Press #2: *GIANT.*"),
    (12.6, 15.6, "Press #3: *RAINBOW.*"),
    (15.6, 17.6, "Then the sign *changed.*"),
    (17.6, 20.2, "Bloop thought about it..."),
    (20.3, 23.0, "Bloop pressed it *anyway.*"),
    (23.3, 26.0, "Now Bloop *guards* the button."),
    (26.0, 28.6, "Forever."),
    (28.6, 31.0, "...good luck, *newbie.*"),
]


def room(ctx, t):
    bg_gradient(ctx, [(0, hexc("#b9a7ff")), (0.75, hexc("#f3d7ff"))])
    # wallpaper dots
    for i in range(9):
        for j in range(13):
            x = i * 130 + (65 if j % 2 else 0)
            y = j * 120 + 40
            if y < GROUND - 40:
                circle(ctx, x, y, 9, (1, 1, 1, 0.22))
    # floor
    ctx.new_path()
    ctx.rectangle(-10, GROUND, W + 20, H - GROUND + 10)
    fill(ctx, hexc("#ffcf8a"))
    ctx.new_path()
    ctx.rectangle(-10, GROUND, W + 20, 14)
    fill(ctx, hexc("#e8a85c"))
    for i in range(10):
        ctx.new_path()
        ctx.move_to(i * 140 - 40, GROUND + 14)
        ctx.line_to(i * 140 - 180, H)
        ctx.set_line_width(6)
        ctx.set_source_rgba(0.9, 0.6, 0.3, 0.35)
        ctx.stroke()


def sign(ctx, t, text_state):
    """text_state: 0 = DO NOT PRESS, 1 = PLEASE STOP. Flip 15.8-16.3."""
    x, y = 640, 880
    flip = prog(t, 15.8, 16.3)
    sx = abs(math.cos(flip * PI)) if 0 < flip < 1 else 1
    wig = math.sin(t * 30) * 0.06 * (prog(t, 3.2, 3.3) * (1 - prog(t, 3.9, 4.1)))
    # pole
    rrect(ctx, x - 14, y, 28, GROUND - 260 - y, 10)
    outline_fill(ctx, hexc("#a07050"), lw=8)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(wig)
    ctx.scale(max(sx, 0.02), 1)
    rrect(ctx, -250, -110, 500, 210, 30)
    red = text_state == 1 and flip >= 0.5
    outline_fill(ctx, hexc("#fff4e0") if not red else hexc("#ffe0e0"), lw=12)
    text_center(ctx, "PLEASE" if red else "DO NOT", 0, -40, 78, hexc("#e8433f"), ink=None)
    text_center(ctx, "STOP!!" if red else "PRESS", 0, 45, 78, hexc("#e8433f"), ink=None)
    ctx.restore()


def button(ctx, t, pressed):
    x, y = BTN_X, GROUND
    # base
    rrect(ctx, x - 170, y - 60, 340, 70, 24)
    outline_fill(ctx, hexc("#5d5f7a"), lw=10)
    dome_h = 70 * (1 - pressed * 0.75)
    ctx.save()
    ctx.translate(x, y - 60)
    ctx.scale(1, dome_h / 120)
    ctx.new_path()
    ctx.arc(0, 0, 120, PI, 2 * PI)
    ctx.close_path()
    ctx.restore()
    outline_fill(ctx, hexc("#ff4d4d"), lw=10)
    ctx.save()
    ctx.translate(x - 50, y - 60 - dome_h * 0.6)
    ctx.scale(1, 0.4)
    circle(ctx, 0, 0, 26, (1, 1, 1, 0.6))
    ctx.restore()
    return y - 60 - dome_h  # top surface


def blob(ctx, x, ground, r, t, color, look=(0, 0), sq=0.0, lid=0.0, wide=0.0, smirk=0.0,
         mouth_open=0.0, cap=False, happy=0.0, phase=0.0, stern=0.0):
    cy = ground - r * (1 - sq)
    blob_path(ctx, x, cy, r, t + phase, wob=0.03, sq=sq)
    outline_fill(ctx, color, lw=max(4, r * 0.07))
    # belly shine
    ctx.save()
    ctx.translate(x - r * 0.45, cy - r * 0.45)
    ctx.rotate(-0.6)
    ctx.scale(1, 0.55)
    circle(ctx, 0, 0, r * 0.18, (1, 1, 1, 0.55))
    ctx.restore()
    ey = cy - r * 0.18
    set_lid_color(color)
    b = blink_amt(t, 3.1, phase)
    eyes(ctx, x, ey, r * 0.24 * (1 + 0.3 * wide), r * 0.33, look=look, blink=b, lid=lid,
         pupil=0.5 - 0.15 * wide, angry=stern)
    blush(ctx, x, cy + r * 0.12, r * 0.55, r * 0.13, 0.35 + 0.2 * happy)
    my = cy + r * 0.3
    if mouth_open > 0.05:
        mouth(ctx, x, my, r * 0.2, 0, lw=r * 0.06, open_=mouth_open)
    elif smirk > 0:
        ctx.new_path()
        ctx.move_to(x - r * 0.18, my)
        ctx.curve_to(x - r * 0.05, my + r * 0.06, x + r * 0.12, my + r * 0.04, x + r * 0.26, my - r * 0.12 * smirk)
        ctx.set_line_width(r * 0.065)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*INK)
        ctx.stroke()
    else:
        mouth(ctx, x, my, r * (0.16 + 0.06 * happy), r * (0.1 + 0.12 * happy - 0.12 * stern), lw=r * 0.065)
    if cap:
        top = cy - r * (0.95 - 0.0)
        ctx.new_path()
        ctx.arc(x, top + r * 0.12, r * 0.5, PI, 2 * PI)
        ctx.close_path()
        outline_fill(ctx, hexc("#2f3f8f"), lw=r * 0.06)
        rrect(ctx, x - r * 0.1, top + r * 0.05, r * 0.75, r * 0.13, r * 0.06)
        outline_fill(ctx, hexc("#1f2a66"), lw=r * 0.05)
        star(ctx, x, top - r * 0.12, r * 0.12, hexc("#ffd23f"), points=5)


def hop_y(t, t0, t1, height):
    p = prog(t, t0, t1)
    return math.sin(p * PI) * height if 0 < p < 1 else 0.0


def draw(ctx, t):
    blackout = 20.3 <= t < 23.0
    if blackout:
        ctx.set_source_rgba(0.03, 0.03, 0.05, 1)
        ctx.paint()
        # two blinking eyes in the dark
        if t > 21.0:
            b = blink_amt(t, 1.4, 0.3)
            for sx in (-1, 1):
                ctx.save()
                ctx.translate(540 + sx * 50, 1150)
                ctx.scale(1, max(0.05, 1 - b))
                circle(ctx, 0, 0, 26, (1, 1, 1, 1))
                circle(ctx, 6, 6, 12, (0.05, 0.05, 0.08, 1))
                ctx.restore()
        captions(ctx, t, CAPS)
        return

    # camera punch-in for comedic beats
    zoom = 1.12
    for a, b, z in ((4.6, 6.0, 0.12), (17.6, 20.2, 0.22), (28.6, 31.0, 0.25)):
        zoom += z * smooth(prog(t, a, a + 0.25)) * (1 - smooth(prog(t, b - 0.1, b)))
    shake = 0
    for ts in (7.25, 10.75, 13.25):
        shake += math.sin(t * 70) * 16 * max(0, 1 - abs(t - ts - 0.1) / 0.25)
    ctx.save()
    focus = (420, 1300) if t < 23 else (560, 1300)
    ctx.translate(focus[0], focus[1])
    ctx.scale(zoom, zoom)
    ctx.translate(-focus[0] + shake, -focus[1])

    room(ctx, t)
    after = t >= 23.0
    sign(ctx, t, 0 if after else 1)

    # ------------------------------------------------ who's on the button?
    on_button = (7.2 <= t < 9.9) or (10.7 <= t < 12.9) or (13.2 <= t < 15.0) or (20.2 <= t < 20.3)
    pressed = 1.0 if on_button else 0.0
    if after and 29.8 <= t:
        pressed = 1.0
    top = button(ctx, t, pressed)

    if not after:
        r0 = 130
        # size multiplier
        size = 1.0
        size *= lerp(1, 0.38, ease_out_back(prog(t, 7.3, 7.8)))
        size *= lerp(1, 1 / 0.38 * 2.7, ease_out_back(prog(t, 10.8, 11.4), 1.3))
        size *= lerp(1, 1 / 2.7, smooth(prog(t, 13.3, 13.9)))
        r = r0 * size
        rainbow = prog(t, 13.3, 13.6)
        col = mix(BLOOP, hsv(t * 0.6, 0.55, 1.0), rainbow)

        # x path
        if t < 2.2:
            x = lerp(-180, 380, smooth(prog(t, 0, 2.2)))
            hop = abs(math.sin(prog(t, 0, 2.2) * PI * 4)) * 70
        elif t < 6.4:
            x, hop = 380, 0
        elif t < 7.2:
            x = lerp(380, BTN_X, smooth(prog(t, 6.4, 7.2)))
            hop = hop_y(t, 6.4, 7.2, 260)
        elif t < 15.0:
            x, hop = BTN_X, 0
            hop += hop_y(t, 9.9, 10.7, 420)
            hop += hop_y(t, 12.9, 13.2, 120)
        elif t < 15.8:
            x = lerp(BTN_X, 380, smooth(prog(t, 15.0, 15.8)))
            hop = hop_y(t, 15.0, 15.8, 200)
        elif t < 19.4:
            x, hop = 380, 0
        else:
            x = lerp(380, BTN_X, smooth(prog(t, 19.4, 20.2)))
            hop = hop_y(t, 19.4, 20.2, 300)
        ground = top if on_button else GROUND
        if 7.2 <= t < 15.0 and not on_button:
            ground = top
        # squash on landings
        sq = 0
        for tl in (7.2, 10.7, 13.2):
            d = t - tl
            if 0 <= d < 0.35:
                sq = 0.25 * math.sin(d / 0.35 * PI)
        if t < 2.2:
            sq = 0.12 * math.cos(prog(t, 0, 2.2) * PI * 8)

        # expressions
        look, lid, wide, smirk, mo = (0.6, 0), 0.0, 0.0, 0.0, 0.0
        if 3.0 <= t < 4.6:
            look = (0.7, -0.8)
        elif 4.6 <= t < 6.4:
            look, lid = (0, 0), 0.35
        elif 7.3 <= t < 9.9:
            look, wide, mo = (0, 0.2), 1.0, 0.0
        elif 11.0 <= t < 12.9:
            look, wide, mo = (0, 0), 0.6, 0.9
        elif 13.6 <= t < 15.6:
            look, smirk = (0.3, -0.3), 0.0
            mo = 0.0
        elif 15.8 <= t < 17.6:
            look, wide = (0.8, -0.8), 0.5
        elif 17.6 <= t < 19.4:
            look, lid, smirk = (0, 0), 0.5, 1.0
        blob(ctx, x, ground - hop, r, t, col, look=look, sq=sq, lid=lid, wide=wide, smirk=smirk,
             mouth_open=mo, happy=1.0 if 13.6 <= t < 15.8 else 0.0)

        if 13.3 <= t < 15.6:
            for i in range(10):
                p = prog(t, 13.3 + i * 0.04, 14.6 + i * 0.04)
                if 0 < p < 1:
                    a = i * 2 * PI / 10
                    star(ctx, x + math.cos(a) * (r + 200 * p), ground - r + math.sin(a) * (r + 200 * p),
                         28 * (1 - p) + 6, hsv(i / 10, 0.6, 1, 1 - p), points=5)
    else:
        # Bloop on guard duty, plus a newcomer
        settle = prog(t, 23.0, 23.4)
        stern = 0.6
        look = (0, 0)
        if 25.0 <= t < 28.6:
            look = (-0.9, 0.1)
        if t >= 28.6:
            look, stern = (-0.5, 0), 0.0
        blob(ctx, 830, GROUND, 120, t, BLOOP, look=look, cap=True, stern=stern,
             sq=0.15 * (1 - settle), wide=0.6 if t >= 29.8 else 0.0, mouth_open=0.8 if t >= 29.8 else 0.0)
        # newbie hops in
        if t >= 24.5:
            nx = lerp(-180, 330, smooth(prog(t, 24.5, 26.5)))
            hop = abs(math.sin(prog(t, 24.5, 26.5) * PI * 4)) * 60
            nlook = (0.6, 0)
            nlid = 0.0
            if 26.6 <= t < 27.8:
                nlook = (0.8, 0.7)  # looks at button
            elif t >= 27.8:
                nlook, nlid = (0, 0), 0.35  # looks at camera...
            smirk = 1.0 if t >= 28.4 else 0.0
            ng, nr = GROUND, 115
            if t >= 29.3:
                nx = lerp(330, BTN_X - 40, smooth(prog(t, 29.3, 29.8)))
                hop = hop_y(t, 29.3, 29.8, 260)
                ng = lerp(GROUND, top, prog(t, 29.3, 29.8))
                nr = 115 * lerp(1, 0.38, ease_out_back(prog(t, 29.9, 30.4)))
            wide = 1.0 if t >= 29.9 else 0.0
            blob(ctx, nx, ng - hop, nr, t, NEWBIE, look=nlook if t < 29.9 else (0, 0.2), lid=nlid if t < 29.9 else 0,
                 smirk=smirk if t < 29.9 else 0, wide=wide, phase=1.3)

    ctx.restore()
    vignette(ctx, 0.25)
    # flash when lights come back
    if 23.0 <= t < 23.4:
        ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - prog(t, 23.0, 23.4)))
        ctx.paint()
    captions(ctx, t, CAPS, y=330)


def sound(m):
    # bouncy F major pizzicato: F  Dm  Bb  C
    chords = [[65, 69, 72], [62, 65, 69], [58, 62, 65], [60, 64, 67]]
    music_bed(m, DUR, chords, bpm=120, beats_per_chord=4, voice="pizz", gain=0.17, pad_gain=0.0,
              bass_gain=0.25, arp=(0, 1, 2, 1, 3, 2, 1, 2), step=0.5)
    m.mute_music(20.3, 23.0)
    for i in range(4):
        m.sfx("hop", 0.27 + i * 0.55, 0.4)
    m.sfx("pop", 3.2, 0.4)
    m.sfx("hop", 6.5, 0.4)
    m.sfx("click", 7.2, 0.8)
    m.sfx("shrink", 7.3, 0.45)
    m.sfx("hop", 10.0, 0.4)
    m.sfx("click", 10.7, 0.8)
    m.sfx("grow", 10.8, 0.5)
    m.sfx("thud", 10.8, 0.5)
    m.sfx("click", 13.2, 0.8)
    m.sfx("magic", 13.3, 0.6)
    m.sfx("flip", 15.85, 0.6)
    m.sfx("hop", 19.5, 0.4)
    m.sfx("click", 20.2, 0.8)
    m.sfx("thud", 20.3, 0.9)
    m.sfx("pop", 23.0, 0.5)
    m.sfx("chime", 23.05, 0.3)
    for i in range(4):
        m.sfx("hop", 24.7 + i * 0.5, 0.35, pan=-0.4)
    m.sfx("boing", 29.4, 0.5)
    m.sfx("click", 29.8, 0.8)
    m.sfx("shrink", 29.9, 0.45)


if __name__ == "__main__":
    render("../output/02_do_not_press.mp4", DUR, draw, sound)

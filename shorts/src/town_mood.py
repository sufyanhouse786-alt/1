"""Captions + sound for 3D short: In this town, houses glow with feelings."""
from engine import caption, prog, hexc, music_bed, W

CAPS = [
    (0.3, 4.5, "In this town, every house *glows* with how its owner feels."),
    (4.5, 8.5, "*Yellow* means happy. *Pink* means in love."),
    (8.5, 12.4, "But one house hadn't glowed in *10 years.*"),
    (12.6, 16.4, "So every morning, a little girl left a *flower* at the door."),
    (16.4, 19.0, "Day after day after *day.*"),
    (19.2, 23.0, "Then one night... the door *opened.*"),
    (23.1, 25.5, "And for the first time in 10 years..."),
    (25.5, 28.4, "...it *glowed.*"),
    (28.6, 31.4, "All it needed was *someone.*"),
    (31.4, 34.0, "Be someone's *color.*"),
]


def overlay(ctx, t, dur):
    if t >= 31.6:
        caption(ctx, "follow for more 'in this town' stories", t - 31.6, dur - 31.6, y=1250, size=46,
                color=hexc("#e8eeff"))


def sound(m):
    # dreamy Eb: Ebmaj7  Cm7  Abmaj7  Bb
    chords = [[63, 67, 70, 74], [60, 63, 67, 70], [56, 60, 63, 67], [58, 62, 65, 70]]
    music_bed(m, 34, chords, bpm=76, voice="bell", gain=0.11, pad_gain=0.08, bass_gain=0.2,
              arp=(0, 2, 1, 3, 2, 4, 3, 1), step=0.5)
    m.sfx("chime", 4.6, 0.3)
    m.sfx("whoosh", 8.3, 0.3)
    m.sfx("pop", 15.4, 0.4)
    for i in range(6):
        m.sfx("pop", 16.7 + i * 0.4, 0.25, pan=0.3)
    m.sfx("whoosh", 16.4, 0.25)
    m.sfx("click", 19.8, 0.7)
    m.sfx("rumble", 19.9, 0.25)
    m.sfx("sparkle", 24.4, 0.25)
    m.sfx("magic", 25.5, 0.7)
    m.sfx("thud", 25.5, 0.4)
    m.sfx("chime", 28.6, 0.4)
    m.sfx("magic", 31.4, 0.35)

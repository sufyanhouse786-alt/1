"""Captions + sound for 3D short: In this town, lying shrinks your house."""
from engine import caption, hexc, music_bed

CAPS = [
    (0.3, 4.0, "In this town, every time you *lie*, your house *shrinks.*"),
    (4.0, 8.0, "Grandma Rose has *never* lied. Look at her house."),
    (8.0, 11.8, "Then the mayor gave a speech..."),
    (11.8, 14.2, "\"I have *NEVER* told a lie!\""),
    (14.2, 16.0, "Uh oh."),
    (16.0, 18.2, "\"And I *LOVE* my job!\""),
    (18.2, 20.2, "Even the dog's house is *bigger.*"),
    (20.3, 24.0, "That night, the mayor slept *outside.*"),
    (24.2, 27.2, "Next day, a kid asked: \"Do you like my *drawing?*\""),
    (27.2, 29.4, "\"Honestly...? It's *terrible.*\""),
    (29.4, 32.0, "Honesty: *+1 room.*"),
]


def overlay(ctx, t, dur):
    if t >= 30.0:
        caption(ctx, "follow for more 'in this town' stories", t - 30.0, dur - 30.0, y=1250, size=46,
                color=hexc("#ffffff"))


def sound(m):
    # bouncy C major pizzicato: C  Am  F  G
    chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
    music_bed(m, 32, chords, bpm=116, beats_per_chord=4, voice="pizz", gain=0.16, pad_gain=0.0,
              bass_gain=0.24, arp=(0, 1, 2, 1, 3, 2, 1, 2), step=0.5)
    m.mute_music(14.25, 15.3)
    m.mute_music(18.25, 19.3)
    m.sfx("chime", 4.1, 0.3)
    for i in range(3):
        m.sfx("pop", 10.0 + i * 0.4, 0.2, pan=0.4 - i * 0.4)
    m.sfx("shrink", 14.6, 0.6)
    m.sfx("pop", 14.6, 0.5)
    m.sfx("shrink", 18.6, 0.6)
    m.sfx("pop", 18.6, 0.5)
    m.sfx("thud", 21.8, 0.4)
    m.sfx("chime", 24.3, 0.3)
    m.sfx("boing", 27.6, 0.3)
    m.sfx("grow", 29.5, 0.6)
    m.sfx("magic", 29.6, 0.6)

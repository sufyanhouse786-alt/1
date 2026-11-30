"""Composite rendered 3D frames (720x1280 jpgs) with captions + music -> 1080x1920 mp4.
usage: python3 composite.py <story> <frames_dir> <out.mp4>"""
import glob
import importlib
import os
import random
import subprocess
import sys

import cairo
import numpy as np
from PIL import Image

from engine import W, H, FPS, Mix, captions, caption, prog, hexc

story, frames_dir, out = sys.argv[1:4]
S = importlib.import_module(f"town_{story}")

frames = sorted(glob.glob(os.path.join(frames_dir, "f*.jpg")))
dur = len(frames) / FPS
wav = out[:-4] + ".wav"
random.seed(1)
m = Mix(dur)
S.sound(m)
m.write(wav, reverb=0.3)

cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
       "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i / FPS
    im = Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS)
    a = np.asarray(im)
    bgra = np.empty((H, W, 4), np.uint8)
    bgra[..., 0] = a[..., 2]
    bgra[..., 1] = a[..., 1]
    bgra[..., 2] = a[..., 0]
    bgra[..., 3] = 255
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    # subtle top gradient so captions always read
    g = cairo.LinearGradient(0, 0, 0, 760)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.38)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, 760)
    ctx.fill()
    if hasattr(S, "overlay"):
        S.overlay(ctx, t, dur)
    captions(ctx, t, S.CAPS, y=380)
    surf.flush()
    p.stdin.write(bgra.tobytes())
p.stdin.close()
p.wait()
os.remove(wav)
print("wrote", out)

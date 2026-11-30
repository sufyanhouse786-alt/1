# Story Shorts

Original animated vertical shorts (1080×1920, 30 fps, H.264 + AAC) for YouTube Shorts, Instagram Reels and TikTok.
Everything — characters, animation, music and sound effects — is generated from code in this folder, so there are no copyright issues.

## The videos (`output/`)

| File | Style | Length | Story |
|---|---|---|---|
| `03_in_this_town_glowing_houses.mp4` | 3D | 34s | Every house glows with how its owner feels — except one. |
| `04_in_this_town_lies_shrink_houses.mp4` | 3D | 32s | Every lie shrinks your house. The mayor gives a speech. |
| `01_drip_the_raindrop.mp4` | 2D | 39s | The smallest raindrop falls from its cloud and finds its way home. |
| `02_do_not_press.mp4` | 2D | 31s | A blob finds a DO NOT PRESS button. Ends in a loop. |

## Upload kit

### 03 — In this town, houses glow
**Title:** In this town, every house glows with how you feel 🏠✨
**Caption:** One house hadn't glowed in 10 years… until a little girl started leaving flowers. 🌸 Be someone's color. #inthistown #animation #3danimation #wholesome #shorts #reels #story
**Pinned comment:** What colour would your house glow right now? 👇

### 04 — In this town, lies shrink houses
**Title:** In this town, every lie shrinks your house 😳
**Caption:** The mayor said he never lies… 🏠➡️🏚️ #inthistown #funny #3danimation #animation #shorts #reels #comedy
**Pinned comment:** How big would YOUR house be? 😂

### 01 — Drip the Raindrop
**Title:** The smallest raindrop just wanted to go home 💧
**Caption:** Sometimes falling is how you help something grow 🌸 #animation #wholesome #shortstory #shorts #reels #motivation

### 02 — DO NOT PRESS
**Title:** He was told DO NOT PRESS… 🔴
**Caption:** Bloop had one job. 😂 Wait for the ending… #animation #funny #shorts #reels #cartoon #relatable
**Tip:** The last shot matches the first press, so it loops nicely and people rewatch it.

### Posting tips
- Post the 3D "In this town" ones first. The format is trending and the first line hooks people straight away.
- Burned-in captions are already at the top and clear of the YouTube and Instagram buttons, so leave auto-captions off.
- Instagram: choose "Original audio" so others can reuse your sound.
- Use the strongest frame as the cover (for example, the gold house glowing or the tiny mayor house).

## Re-rendering / making more

2D shorts (Python + cairo):
```bash
pip install pycairo numpy pillow
cd shorts/src && python3 story_raindrop.py && python3 story_button.py
```

3D shorts (three.js rendered in headless Chromium, then captions + music composited in Python):
```bash
cd shorts/town3d && npm install
node capture.js mood /tmp/frames_mood           # renders 3D frames
cd ../src && python3 composite.py mood /tmp/frames_mood ../output/03_in_this_town_glowing_houses.mp4
```
- `town3d/lib.js` – toy-town kit (houses, people, trees, lamps, lights, sparkles, camera paths)
- `town3d/<story>.js` – one scene and timeline per story
- `src/town_<story>.py` – captions + music/SFX for that story
- `src/engine.py` – captions, synthesised music and sound effects, ffmpeg output

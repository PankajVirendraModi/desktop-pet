"""Procedural sprite generation for desktop pets.

All sprites are drawn from scratch with Pillow primitives (no external
art assets, so there are no licensing concerns). Each sprite is drawn
flat-shaded directly onto a solid "chroma key" background color. On
Windows, PetWindow uses Tk's `-transparentcolor` window attribute to
make that exact color see-through *and* click-through, which is how
the pet appears to float over the desktop with no visible window
border.

Each `<skin>_frames(state)` function returns a list of PIL Images for
one animation state. PetWindow cycles through the list based on
PetBrain.frame_index.
"""

from PIL import Image, ImageDraw, ImageFont

CANVAS = 64
KEY_COLOR = (255, 0, 255)  # magenta chroma key -- must match PetWindow.TRANSPARENT_COLOR
STATES = ("idle", "walk", "drag", "sleep", "fall")

_font = ImageFont.load_default()


def _canvas():
    return Image.new("RGB", (CANVAS, CANVAS), KEY_COLOR)


def _mirror_set(frames):
    """Given right-facing frames, return the left-facing mirrored set."""
    return [f.transpose(Image.FLIP_LEFT_RIGHT) for f in frames]


# --------------------------------------------------------------------------
# CAT
# --------------------------------------------------------------------------

def _cat_base(d, leg_offset=0, ear_twitch=False, eyes_closed=False,
              startled=False, sleepy_text=False):
    body = (60, 60, 65)
    belly = (112, 112, 120)
    d.ellipse([14, 26, 50, 56], fill=body)
    d.ellipse([22, 38, 42, 54], fill=belly)
    d.ellipse([16, 10, 48, 38], fill=body)
    dy = -3 if ear_twitch else 0
    d.polygon([(16, 16), (22, 4 + dy), (26, 18)], fill=body)
    d.polygon([(48, 16), (42, 4 - dy), (38, 18)], fill=body)
    if eyes_closed:
        d.line([(23, 24), (28, 24)], fill=(20, 20, 20), width=2)
        d.line([(36, 24), (41, 24)], fill=(20, 20, 20), width=2)
    elif startled:
        d.ellipse([22, 19, 29, 26], fill=(255, 255, 255))
        d.ellipse([35, 19, 42, 26], fill=(255, 255, 255))
        d.ellipse([24, 21, 27, 24], fill=(20, 20, 20))
        d.ellipse([37, 21, 40, 24], fill=(20, 20, 20))
    else:
        d.ellipse([23, 21, 28, 26], fill=(20, 20, 20))
        d.ellipse([36, 21, 41, 26], fill=(20, 20, 20))
    d.polygon([(30, 29), (34, 29), (32, 32)], fill=(200, 130, 140))
    d.line([(50, 44), (58, 44 + leg_offset)], fill=body, width=5)
    d.rectangle([20, 54, 26, 60 + leg_offset], fill=body)
    d.rectangle([38, 54, 44, 60 - leg_offset], fill=body)
    if sleepy_text:
        d.text((44, 4), "z", font=_font, fill=(230, 230, 230))
        d.text((52, 0), "Z", font=_font, fill=(230, 230, 230))
    if startled:
        d.text((30, 0), "!", font=_font, fill=(240, 200, 40))


def cat_frames(state):
    right = []
    if state == "idle":
        for eyes_closed in (False, False, True, False):
            img = _canvas(); _cat_base(ImageDraw.Draw(img), eyes_closed=eyes_closed)
            right.append(img)
    elif state == "walk":
        for leg in (-3, 3, -3, 3):
            img = _canvas(); _cat_base(ImageDraw.Draw(img), leg_offset=leg)
            right.append(img)
    elif state == "drag":
        img = _canvas(); _cat_base(ImageDraw.Draw(img), ear_twitch=True, startled=True)
        right.append(img)
    elif state == "sleep":
        for _ in range(2):
            img = _canvas(); _cat_base(ImageDraw.Draw(img), eyes_closed=True, sleepy_text=True)
            right.append(img)
    elif state == "fall":
        img = _canvas(); _cat_base(ImageDraw.Draw(img), startled=True)
        right.append(img)
    return right


# --------------------------------------------------------------------------
# DOG
# --------------------------------------------------------------------------

def _dog_base(d, leg_offset=0, tail_wag=0, eyes_closed=False, startled=False,
              sleepy_text=False, tongue=False):
    body = (170, 120, 70)
    spot = (120, 82, 46)
    d.ellipse([12, 28, 52, 58], fill=body)
    d.ellipse([32, 30, 50, 46], fill=spot)
    d.ellipse([14, 8, 50, 40], fill=body)
    d.polygon([(14, 18), (6, 32), (20, 26)], fill=spot)
    d.polygon([(50, 18), (58, 32), (44, 26)], fill=spot)
    if eyes_closed:
        d.line([(22, 24), (27, 24)], fill=(20, 20, 20), width=2)
        d.line([(36, 24), (41, 24)], fill=(20, 20, 20), width=2)
    elif startled:
        d.ellipse([20, 18, 28, 26], fill=(255, 255, 255))
        d.ellipse([35, 18, 43, 26], fill=(255, 255, 255))
        d.ellipse([22, 20, 26, 24], fill=(20, 20, 20))
        d.ellipse([37, 20, 41, 24], fill=(20, 20, 20))
    else:
        d.ellipse([21, 20, 27, 26], fill=(20, 20, 20))
        d.ellipse([36, 20, 42, 26], fill=(20, 20, 20))
    d.ellipse([28, 28, 36, 34], fill=(30, 30, 30))
    if tongue:
        d.rectangle([30, 34, 34, 40], fill=(230, 130, 140))
    d.line([(52, 40), (60, 40 - tail_wag)], fill=body, width=5)
    d.rectangle([18, 56, 24, 62 + leg_offset], fill=body)
    d.rectangle([40, 56, 46, 62 - leg_offset], fill=body)
    if sleepy_text:
        d.text((44, 4), "z", font=_font, fill=(230, 230, 230))
        d.text((52, 0), "Z", font=_font, fill=(230, 230, 230))
    if startled:
        d.text((30, 0), "!", font=_font, fill=(240, 200, 40))


def dog_frames(state):
    right = []
    if state == "idle":
        for wag in (-2, 2, -2, 2):
            img = _canvas(); _dog_base(ImageDraw.Draw(img), tail_wag=wag)
            right.append(img)
    elif state == "walk":
        for leg in (-3, 3, -3, 3):
            img = _canvas(); _dog_base(ImageDraw.Draw(img), leg_offset=leg, tail_wag=3, tongue=True)
            right.append(img)
    elif state == "drag":
        img = _canvas(); _dog_base(ImageDraw.Draw(img), startled=True)
        right.append(img)
    elif state == "sleep":
        for _ in range(2):
            img = _canvas(); _dog_base(ImageDraw.Draw(img), eyes_closed=True, sleepy_text=True)
            right.append(img)
    elif state == "fall":
        img = _canvas(); _dog_base(ImageDraw.Draw(img), startled=True)
        right.append(img)
    return right


# --------------------------------------------------------------------------
# SLIME
# --------------------------------------------------------------------------

def _slime_base(d, squish=0, eyes_closed=False, startled=False, sleepy_text=False):
    color = (90, 190, 140)
    highlight = (150, 225, 190)
    top = 20 + squish
    d.ellipse([14, top, 50, 58], fill=color)
    d.ellipse([20, top + 6, 30, top + 14], fill=highlight)
    ey = top + 14
    if eyes_closed:
        d.line([(23, ey), (28, ey)], fill=(20, 20, 20), width=2)
        d.line([(36, ey), (41, ey)], fill=(20, 20, 20), width=2)
    elif startled:
        d.ellipse([22, ey - 3, 29, ey + 4], fill=(255, 255, 255))
        d.ellipse([35, ey - 3, 42, ey + 4], fill=(255, 255, 255))
        d.ellipse([24, ey - 1, 27, ey + 2], fill=(20, 20, 20))
        d.ellipse([37, ey - 1, 40, ey + 2], fill=(20, 20, 20))
    else:
        d.ellipse([23, ey - 2, 28, ey + 3], fill=(20, 20, 20))
        d.ellipse([36, ey - 2, 41, ey + 3], fill=(20, 20, 20))
    if sleepy_text:
        d.text((44, 4), "z", font=_font, fill=(230, 230, 230))
        d.text((52, 0), "Z", font=_font, fill=(230, 230, 230))
    if startled:
        d.text((30, 0), "!", font=_font, fill=(240, 200, 40))


def slime_frames(state):
    right = []
    if state == "idle":
        for squish in (0, 2, 0, -1):
            img = _canvas(); _slime_base(ImageDraw.Draw(img), squish=squish)
            right.append(img)
    elif state == "walk":
        for squish in (4, -2, 4, -2):
            img = _canvas(); _slime_base(ImageDraw.Draw(img), squish=squish)
            right.append(img)
    elif state == "drag":
        img = _canvas(); _slime_base(ImageDraw.Draw(img), startled=True)
        right.append(img)
    elif state == "sleep":
        for _ in range(2):
            img = _canvas(); _slime_base(ImageDraw.Draw(img), eyes_closed=True, sleepy_text=True)
            right.append(img)
    elif state == "fall":
        img = _canvas(); _slime_base(ImageDraw.Draw(img), squish=-6, startled=True)
        right.append(img)
    return right


SKINS = {
    "cat": cat_frames,
    "dog": dog_frames,
    "slime": slime_frames,
}


def frames_for(skin, state, facing_right=True):
    """Return the correctly-mirrored frame list for a skin/state/direction."""
    gen = SKINS[skin]
    frames = gen(state)
    if not facing_right:
        frames = _mirror_set(frames)
    return frames

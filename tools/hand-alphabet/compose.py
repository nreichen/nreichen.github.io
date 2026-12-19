"""Set text in Nathan's hand-drawn alphabet. Writes 3 transparent PNG frames.

Letters bounce a little off the line, lean and change size slightly, the way
handwriting does. The bounce is fixed per letter position (same seed, same
result), so all 3 frames keep the same layout and only the lines wiggle.

usage: python3 compose.py "Seattle Summer 2025" out_prefix [--height 165] [--seed 1] [--bounce 1]

import it too: from compose import compose; frames = compose("fin", "/path/to/Nathan Hand Alphabet")
"""
import argparse, os, zlib, json
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 330; H = 480; XH = 165.0   # x-height of the PNGs, outline included
PUNCT = {'.': 'period', ',': 'comma', "'": 'apostrophe', '"': 'quotedbl', '!': 'exclam', '?': 'question',
         '&': 'ampersand', '-': 'hyphen', '(': 'parenleft', ')': 'parenright', ':': 'colon', ';': 'semicolon',
         '/': 'slash', '·': 'middot'}

def glyph_path(root, ch, f):
    if ch.islower(): return os.path.join(root, 'lowercase', f'{ch}_{f}.png')
    if ch.isupper(): return os.path.join(root, 'uppercase', f'{ch}_{f}.png')
    if ch.isdigit(): return os.path.join(root, 'digits', f'{ch}_{f}.png')
    if ch in PUNCT: return os.path.join(root, 'punctuation', f'{PUNCT[ch]}_{f}.png')
    raise KeyError(ch)

def compose(text, root, seed=1, bounce=1.0, tracking=-4, space=0.526):
    rng_line = np.random.default_rng(zlib.crc32(f'{text}|{seed}'.encode()))
    frames = []
    # one layout for all three frames
    layout = []
    x = 0.0
    for i, ch in enumerate(text):
        if ch == ' ':
            x += space * XH; continue
        r = np.random.default_rng(zlib.crc32(f'{text}|{seed}|{i}'.encode()))
        dy = float(np.clip(r.normal(0, 6.5), -13, 13)) * bounce
        sc = float(np.clip(r.normal(1, 0.025), 0.95, 1.05)) ** bounce
        rot = float(np.clip(r.normal(0, 1.8), -4, 4)) * bounce
        gap = float(r.normal(0, 3)) * bounce
        layout.append((ch, x, dy, sc, rot, r.normal(0, 1.2, 2)))
        w = Image.open(glyph_path(root, ch, 1)).size[0]
        x += w * sc + tracking + gap
    width = int(x + 60)
    for f in (1, 2, 3):
        canvas = Image.new('RGBA', (width, H), (0, 0, 0, 0))
        for ch, gx, dy, sc, rot, jit in layout:
            g = Image.open(glyph_path(root, ch, f)).convert('RGBA')
            w, h = g.size
            g = g.resize((max(1, round(w * sc)), max(1, round(h * sc))), Image.LANCZOS)
            # rotate around the point where the letter meets the line
            pivot = (g.size[0] / 2, BASE * sc)
            g = g.rotate(rot, resample=Image.BICUBIC, center=pivot)
            px = int(round(gx + 30 + jit[0] * (f - 2)))
            py = int(round(BASE - BASE * sc + dy + jit[1] * (f - 2)))
            canvas.alpha_composite(g, (px, py)) if py >= 0 else canvas.alpha_composite(g.crop((0, -py, g.size[0], g.size[1])), (px, 0))
        frames.append(canvas)
    return frames

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('text'); ap.add_argument('out')
    ap.add_argument('--root', default=HERE); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--height', type=float, default=XH, help='x-height in px for the output')
    ap.add_argument('--bounce', type=float, default=1.0)
    a = ap.parse_args()
    fr = compose(a.text, a.root, a.seed, a.bounce)
    s = a.height / XH
    for k, im in enumerate(fr, 1):
        if s != 1: im = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
        im.save(f'{a.out}_{k}.png')
    print('wrote', [f'{a.out}_{k}.png' for k in (1, 2, 3)])

#!/usr/bin/env python3
"""Make the caret and the line in the film page's labels from Nathan's own
drawings: the caret is the lowercase "v" of his hand alphabet, flattened; the
line is three bars of his menu drawing with their middles stretched. Three
drawings each, saved to images/logos/gallery/. Needs Pillow.

    python3 tools/gallery_marks.py
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'images/logos/gallery'
OUT.mkdir(parents=True, exist_ok=True)


def save(drawings, name):
    """Center the drawings on one canvas, so they line up when they step."""
    width = max(d.width for d in drawings) + 4
    height = max(d.height for d in drawings) + 4
    for number, drawing in enumerate(drawings, 1):
        canvas = Image.new('RGBA', (width, height))
        canvas.paste(drawing, ((width - drawing.width) // 2, (height - drawing.height) // 2))
        canvas.quantize(64, method=Image.Quantize.FASTOCTREE).save(OUT / f'{name}-{number}.png', optimize=True)
    print(name, width, 'x', height)


carets = []
for number in (1, 2, 3):
    letter = Image.open(ROOT / f'tools/hand-alphabet/lowercase/v_{number}.png').convert('RGBA')
    letter = letter.crop(letter.getbbox())
    carets.append(letter.resize((round(letter.width * 0.6), round(letter.height * 0.36)), Image.LANCZOS))
save(carets, 'caret')

# (menu drawing, top and bottom of one of its bars, lean in degrees)
lines = []
for number, top, bottom, lean in ((1, 253, 392, 0.3), (3, 470, 610, -0.3), (1, 483, 623, 0)):
    bar = Image.open(ROOT / f'images/logos/menu/{number}.png').convert('RGBA').crop((0, top, 777, bottom))
    bar = bar.crop(bar.getbbox())
    bar = bar.resize((round(bar.width * 0.09), round(bar.height * 0.09)), Image.LANCZOS)
    end, middle = bar.height, 400
    line = Image.new('RGBA', (2 * end + middle, bar.height))
    line.paste(bar.crop((0, 0, end, bar.height)), (0, 0))
    line.paste(bar.crop((end, 0, bar.width - end, bar.height)).resize((middle, bar.height), Image.LANCZOS), (end, 0))
    line.paste(bar.crop((bar.width - end, 0, bar.width, bar.height)), (end + middle, 0))
    lines.append(line.rotate(lean, Image.BICUBIC, expand=True))
save(lines, 'line')

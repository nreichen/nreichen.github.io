"""Pack Nathan's hand alphabet into three small sheets for the website.

Usage: python3 tools/alphabet_sheets.py     (needs Pillow)

Reads tools/hand-alphabet/ (every character, 3 drawings each) and writes
images/alphabet/1.png, 2.png, 3.png (one sheet per drawing, all laid out the
same) and letters.json (where each character sits). drawings.js uses them to
write text in the alphabet right on the page. Rerun this if the alphabet in
tools/hand-alphabet/ changes.
"""
import json, os
from PIL import Image

BAND = (15, 440)      # same band of the 480px canvas as tools/drawn_words.py
HEIGHT = 108          # 3x the 36px the site shows, like the other drawings
SHEET_WIDTH = 1600
PAD = 2

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
root = os.path.join(repo, 'tools', 'hand-alphabet')
out = os.path.join(repo, 'images', 'alphabet')
os.makedirs(out, exist_ok=True)
glyphs = json.load(open(os.path.join(root, 'metrics.json')))['glyphs']
scale = HEIGHT / (BAND[1] - BAND[0])

letters, drawings, x, y = {}, [[], [], []], 0, 0
for char, info in glyphs.items():
    images = [Image.open(os.path.join(root, f)).convert('RGBA') for f in info['files']]
    full = images[0].width
    width = round(full * scale)
    if x + width > SHEET_WIDTH:
        x, y = 0, y + HEIGHT + PAD
    letters[char] = {'x': x, 'y': y, 'w': width, 'full': full}
    for sheet, im in zip(drawings, images):
        assert im.width == full, char
        sheet.append((im.crop((0, BAND[0], full, BAND[1])).resize((width, HEIGHT), Image.LANCZOS), (x, y)))
    x += width + PAD

for number, sheet in enumerate(drawings, 1):
    canvas = Image.new('RGBA', (SHEET_WIDTH, y + HEIGHT), (0, 0, 0, 0))
    for im, spot in sheet:
        canvas.paste(im, spot)
    canvas = canvas.quantize(colors=64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    dest = os.path.join(out, f'{number}.png')
    canvas.save(dest, optimize=True)
    print(dest, canvas.size, os.path.getsize(dest), 'bytes')
with open(os.path.join(out, 'letters.json'), 'w', encoding='utf-8') as f:
    json.dump(letters, f, ensure_ascii=False, separators=(',', ':'))
print(len(letters), 'characters:', ''.join(letters))

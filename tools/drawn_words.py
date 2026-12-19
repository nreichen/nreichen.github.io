"""Make sidebar labels in Nathan's hand-drawn alphabet.

Usage: python3 tools/drawn_words.py ALPHABET_DIR "35mm Film" film "Super 8" super8
                                     (pairs of TEXT NAME; needs numpy and Pillow)

ALPHABET_DIR is the "Nathan Hand Alphabet" folder (in Nathan's Drive under
Film, as "Nathan Hand Alphabet.zip"; unzip it first). Its compose.py sets
each word and gives 3 drawings ("frames") of it, the same 1 2 3 idea as
the title, menu and moon.

Writes images/logos/sidebar/NAME/1.png, 2.png, 3.png from the repo root.
Every word is cut from the same band of the alphabet's canvas (top of the
capitals to the bottom of the tails) and scaled the same way, so all the
labels have letters of one size on one baseline. Width is trimmed to the
word. Saved 3x the size shown on the site, as 64-colour PNGs like the other
logo frames.
"""
import os, sys
from PIL import Image

BAND = (15, 440)      # rows of the alphabet's 480px canvas: capitals' tops
                      # (with bounce) down to the bottom of g/p/y tails
OUT_HEIGHT = 108      # 3x the 36px the sidebar shows

root = sys.argv[1]
pairs = sys.argv[2:]
sys.path.insert(0, root)
from compose import compose  # noqa: E402  (from the alphabet folder)

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for text, name in zip(pairs[::2], pairs[1::2]):
    frames = compose(text, root)
    boxes = [f.getchannel('A').getbbox() for f in frames]
    left = min(b[0] for b in boxes) - 4
    right = max(b[2] for b in boxes) + 4
    out = os.path.join(repo, 'images', 'logos', 'sidebar', name)
    os.makedirs(out, exist_ok=True)
    scale = OUT_HEIGHT / (BAND[1] - BAND[0])
    for k, f in enumerate(frames, 1):
        im = f.crop((left, BAND[0], right, BAND[1]))
        im = im.resize((round(im.width * scale), OUT_HEIGHT), Image.LANCZOS)
        im = im.quantize(colors=64, method=Image.Quantize.FASTOCTREE,
                         dither=Image.Dither.NONE)
        dest = os.path.join(out, f'{k}.png')
        im.save(dest, optimize=True)
        print(dest, im.size, os.path.getsize(dest), 'bytes')

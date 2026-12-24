"""Turn a scan of several frames side by side into stills that bounce.

Some of Nathan's shots are one scan of four frames in a row (four lenses, or
four quick exposures). This cuts them apart, lines each one up on the main
subject, and crops all of them to the area they share, so the subject holds
still while everything else moves, like the RETO shots. The frames' brightness
is evened out too (each lens lets in a little more or less light), or the
picture would flicker as it bounces.

    python3 tools/strip_frames.py SCAN.jpg images/photography/00010 \\
        --frames "L,T,R,B  L,T,R,B  ..." --subject L,T,R,B

writes 00010.jpg, 00010-2.jpg and so on. Give the entry in photos.js
`bounce: 4` (the number of frames). Boxes are pixels in the scan: --frames is
the clean part of each frame, inside the light bands where two overlap;
--subject is the thing to hold still, as it sits in the first frame. Use the
original scan from Drive (3000px), not the site's old copy. Needs numpy and
Pillow. What was used for the four on the site:

  duty free store   --subject 612,383,1365,520 --frames
    "426,26,1574,801 426,816,1574,1487 426,1502,1574,2167 426,2181,1574,2970"
  grassy bank       --subject 330,780,760,1340 --frames
    "24,420,797,1582 832,420,1478,1582 1515,420,2165,1582 2202,420,2976,1582"
  white boat        --subject 400,900,780,1280 --frames
    "24,426,799,1598 836,426,1485,1598 1520,426,2168,1598 2203,426,2982,1598"
  cyclists          --subject 480,1015,660,1290 --frames
    "30,421,800,1584 838,421,1482,1584 1522,421,2164,1584 2204,421,2980,1584"
"""
import argparse
import numpy as np
from PIL import Image


def boxes(text):
    return [tuple(int(v) for v in box.split(',')) for box in text.split()]


def find(subject, frame):
    """Where the subject best matches in the frame: x, y (to a fraction of a
    pixel) and how well (1 is a perfect match)."""
    h, w = subject.shape
    pattern = subject - subject.mean()
    size = [n + m for n, m in zip(frame.shape, subject.shape)]
    spectrum = np.fft.rfft2(frame, size)

    def slide(kernel):
        full = np.fft.irfft2(spectrum_of * np.conj(np.fft.rfft2(kernel, size)), size)
        return full[:frame.shape[0] - h + 1, :frame.shape[1] - w + 1]

    spectrum_of = spectrum
    match = slide(pattern)
    ones = np.ones_like(subject)
    total = slide(ones)
    spectrum_of = np.fft.rfft2(frame ** 2, size)
    spread = np.maximum(slide(ones) - total ** 2 / ones.size, 1e-6)
    score = match / np.sqrt(spread * (pattern ** 2).sum())
    y, x = np.unravel_index(score.argmax(), score.shape)

    def between(before, here, after):
        bend = before - 2 * here + after
        return 0 if bend == 0 else (before - after) / (2 * bend)

    dx = between(*score[y, x - 1:x + 2]) if 0 < x < score.shape[1] - 1 else 0
    dy = between(*score[y - 1:y + 2, x]) if 0 < y < score.shape[0] - 1 else 0
    return x + dx, y + dy, score[y, x]


def level(stills):
    """Match the stills' brightness with a gentle curve each. It's judged on
    the spots that stay the same, so real changes in the scene don't count."""
    soft = np.stack([np.asarray(still.convert('L').resize((60, 60), Image.BOX),
                                dtype=np.float64) for still in stills]).clip(4, 251) / 255
    target = np.median(soft, axis=0)
    for still, one in zip(stills, soft):
        curve = float(np.median(np.log(target) / np.log(one)))
        print(f'brightness curve {curve:.3f}')
        yield still.point([round(255 * (v / 255) ** curve) for v in range(256)] * 3)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('scan')
    p.add_argument('out')
    p.add_argument('--frames', required=True, type=boxes)
    p.add_argument('--subject', required=True, type=boxes)
    a = p.parse_args()

    scan = Image.open(a.scan).convert('RGB')
    gray = np.asarray(scan.convert('L'), dtype=np.float64)
    left, top, right, bottom = a.subject[0]
    subject = gray[top:bottom, left:right]
    spots = []
    for number, (l, t, r, b) in enumerate(a.frames, 1):
        x, y, score = find(subject, gray[t:b, l:r])
        spots.append((l + x, t + y))
        print(f'frame {number}: subject at {l + x:.1f}, {t + y:.1f}, match {score:.3f}')

    # How far every frame reaches on each side of the subject
    reach = [min(s[0] - f[0] for s, f in zip(spots, a.frames)),
             min(s[1] - f[1] for s, f in zip(spots, a.frames)),
             min(f[2] - s[0] for s, f in zip(spots, a.frames)),
             min(f[3] - s[1] for s, f in zip(spots, a.frames))]
    west, north = int(reach[0]), int(reach[1])
    size = (west + int(reach[2]), north + int(reach[3]))
    print('stills are %d x %d' % size)
    stills = [scan.transform(size, Image.AFFINE,
                             (1, 0, x - west, 0, 1, y - north), Image.BICUBIC)
              for x, y in spots]
    for number, still in enumerate(level(stills), 1):
        still.save(a.out + ('' if number == 1 else f'-{number}') + '.jpg',
                   quality=82, progressive=True, optimize=True)


if __name__ == '__main__':
    main()

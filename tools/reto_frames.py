"""Turn a RETO 3D clip into the three stills the site bounces between.

The RETO app's clips are three stills looped 1 2 3 2. The site shows the
stills themselves, stepped by the same clock as Nathan's drawings
(drawings.js), so they all move together.

    python3 tools/reto_frames.py CLIP.mp4 images/photography/00060

writes 00060.jpg, 00060-2.jpg and 00060-3.jpg. Give the entry in photos.js
`bounce: 3` and the plain .jpg as its src. Needs ffmpeg, numpy and Pillow.
"""
import subprocess, sys
import numpy as np
from PIL import Image


def stills(clip):
    size = subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
         'stream=width,height', '-of', 'csv=p=0', clip],
        capture_output=True, text=True, check=True).stdout.strip().split(',')
    w, h = int(size[0]), int(size[1])
    raw = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', clip, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
        capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    # Group the repeats of each still, in the order they first appear, and
    # average them: that cleans off the video's compression
    # (compared blurred, so film grain doesn't count as a difference)
    n = 12
    small = frames[:, :h // n * n, :w // n * n].mean(-1, dtype=np.float32)
    small = small.reshape(len(frames), h // n, n, w // n, n).mean((2, 4))
    first, groups = [], []
    for i, picture in enumerate(small):
        gaps = [abs(picture - small[f]).mean() for f in first]
        if gaps and min(gaps) < 2.2:
            groups[int(np.argmin(gaps))].append(i)
        else:
            first.append(i)
            groups.append([i])
    if len(groups) != 3:
        sys.exit(f'{clip}: expected 3 stills, found {len(groups)}')
    for group in groups:
        yield Image.fromarray((frames[group[:12]].astype(np.float32).mean(0) + 0.5).astype('uint8'))


if __name__ == '__main__':
    clip, out = sys.argv[1:3]
    for number, still in enumerate(stills(clip), 1):
        still.save(out + ('' if number == 1 else f'-{number}') + '.jpg',
                   quality=82, progressive=True, optimize=True)

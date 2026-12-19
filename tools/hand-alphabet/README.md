# Nathan Hand Alphabet

Hand-drawn letters that match the nathan·reichen title on Nathan's website: a cream fill (#F8F1EA) with a dark outline (#333333). Every character has 3 slightly different drawings. Show them in the order 1, 2, 3, 2 and repeat, one step every 0.5 seconds, and the lines wiggle the way the website title does.

The 8 letters of the website title (a, c, e, h, i, n, r, t) were copied from Nathan's own drawings. The rest of the set was drawn to match them.

## What's inside

- `lowercase/`: a to z
- `uppercase/`: A to Z
- `digits/`: 0 to 9
- `punctuation/`: . , ' " ! ? & - ( ) : ; / ·
- `compose.py`: sets a line of text and writes its 3 frames
- `metrics.json`: sizes, colours, and the width of every character
- `preview.jpg` and `preview.gif`: the whole set, still and wiggling

Files are named `<character>_<frame>.png`, for example `lowercase/a_1.png` or `uppercase/S_2.png`. Punctuation uses names instead of symbols:

| Character | Name | Character | Name |
|---|---|---|---|
| . | period | - | hyphen |
| , | comma | ( | parenleft |
| ' | apostrophe | ) | parenright |
| " | quotedbl | : | colon |
| ! | exclam | ; | semicolon |
| ? | question | / | slash |
| & | ampersand | · | middot |

## Sizes

- Every PNG is 480 px tall with a transparent background, and every PNG uses the same baseline. Place letters side by side with their top edges level and they sit on one line.
- The 3 frames of a character are exactly the same size, so they swap in place.
- Measured to the outside of the outline:
  - The baseline is at y ≈ 343.
  - Small letters (a, c, e…) are about 165 px tall.
  - Tall letters (b, d, h…) reach about 294 px above the baseline.
  - Capitals are about 276 px tall.
  - Tails (g, j, p, q, y) drop about 86 px below the baseline.
- At full size the stroke is 26 px and the outline is 9 px. Below about 30% scale the outline gets too thin to see.

## Setting a line of text

Needs Python 3 with numpy and Pillow.

```
python3 compose.py "Seattle Summer 2025" title
```

That writes `title_1.png`, `title_2.png` and `title_3.png`. Each letter gets a small bounce off the line, a slight lean and a slight change in size, the way handwriting does. The layout is fixed for the whole line, so the 3 frames line up and only the strokes move.

Options:

- `--height 100`: small letters 100 px tall (default 165, full size)
- `--seed 2`: a different bounce for the same words
- `--bounce 0`: letters sit on a straight line; `1` is the default

From Python: `from compose import compose; frames = compose("fin", "/path/to/Nathan Hand Alphabet")` returns the 3 frames as images.

## Animating

Step through the frames in the order 1, 2, 3, 2 and repeat, changing every 0.5 s. That is every 9 video frames at 18 fps, every 12 at 24 fps, and every 15 at 30 fps.

In a video editor, lay the 3 PNGs on a track as 0.5 s clips in that order and copy the group for as long as the title stays up.

With ffmpeg, this puts a wiggling title in the centre of a 24 fps video from 2 s to 8 s:

```
cp title_1.png w_1.png; cp title_2.png w_2.png; cp title_3.png w_3.png; cp title_2.png w_4.png
ffmpeg -i film.mp4 -framerate 2 -start_number 1 -i w_%d.png -filter_complex \
  "[1:v]loop=loop=-1:size=4,fps=24,setpts=PTS+2/TB[t];[0:v][t]overlay=(W-w)/2:(H-h)/2:enable='gte(t,2)*lt(t,8)':shortest=1" \
  -c:a copy titled.mp4
```

Change `fps=24` to the frame rate of the video.

## First used

The opening titles ("Seattle Summer 2025" and "on Super 8") and the "fin" end card of the Seattle Summer Super 8 tapes, December 2026.

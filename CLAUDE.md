# nathanreichen.com — site notes

## Hosting

| Layer | Provider | Notes |
|---|---|---|
| Web hosting | **GitHub Pages** | Repo `nreichen/nreichen.github.io` (user-pages repo, serves from `main`) |
| Custom domain | `nathanreichen.com` | Set via the `CNAME` file at repo root — do not delete it, GitHub rewrites it from the Pages settings |
| Domain registrar / DNS | **GoDaddy** (user-reported, not yet verified) | Confirm at https://dcc.godaddy.com/domains — the DNS records live wherever the nameservers point |

The site is plain static HTML (`index.html` + `images/`), no build step. `.nojekyll`
is present, so GitHub serves the files as-is rather than running Jekyll.

## All writing is the owner's

Every piece of prose on the site (pages, blurbs, About, blog posts, the
/ai page) is written by the owner himself (owner's rule, 2026-12-21; the
/ai page says so). Claude builds pages and puts his words in exactly as
given; it never drafts, rewrites or pads site text. If a page needs words
he hasn't written, leave a clear placeholder and ask him. Small interface
labels Claude added earlier ("… coming soon." lines, alt text) are the
exception he should know about; ask before adding new ones.

## Workflow

Commit and push directly to `main` (owner's preference since 2026-11-06) — no
feature branches or pull requests. `main` is what GitHub Pages serves, so
every push is live within about a minute. Before pushing, test in a browser:
serve the repo with `python3 -m http.server` and check light and dark mode
(`prefers-color-scheme`) at desktop and phone widths.

The owner uploads images through github.com ("Add files via upload"), which
commits straight to `main`, so pull before starting work.

## DNS records GitHub Pages expects

GitHub Pages reports **"DNS check successful"** — the A records below are
correct and GoDaddy forwarding is NOT in play.

Apex (`nathanreichen.com`) — four A records, **not** a GoDaddy "Forwarding" rule:

    185.199.108.153
    185.199.109.153
    185.199.110.153
    185.199.111.153

Optionally `www` as a CNAME to `nreichen.github.io`.

**GoDaddy Domain Forwarding must be off.** GoDaddy's forwarding serves the
redirect over plain HTTP from its own parking servers, which permanently
breaks HTTPS for a GitHub Pages custom domain. It is the most common cause
of a "Not Secure" badge on this setup.

## HTTPS

Pages settings live at
**https://github.com/nreichen/nreichen.github.io/settings/pages** — the
*repository* Settings tab, not the account-level `github.com/settings/pages`
page. The account-level one only handles "Verified domains", an optional
anti-takeover feature that is unrelated to certs and HTTPS.

GitHub provisions a free Let's Encrypt cert for the custom domain once DNS
resolves to the IPs above. Then tick **Enforce HTTPS** so `http://` redirects
to `https://`.

**Resolved 2026-10-15.** The cert had never been issued (the checkbox read
"a certificate has not yet been issued" for ~18 months despite DNS passing).
Removing and re-adding the custom domain in Pages settings retriggered
provisioning and fixed it — visible on `main` as a `Delete CNAME` /
`Create CNAME` commit pair. GitHub does not retry a failed provisioning job on
its own, so that is the first thing to try if it ever recurs.

If remove/re-add doesn't work, check the apex for:

- A **CAA record** that doesn't authorize `letsencrypt.org` — blocks issuance
  silently.
- Any **AAAA record** — Pages has no IPv6 on the apex, and Let's Encrypt
  prefers IPv6 when one exists, so a stale AAAA breaks validation while
  GitHub's DNS check (A records only) still passes.

## Background picture and light/dark mode

The site has a light and a dark version. The visitor's device setting
(`prefers-color-scheme`) picks one until they click the night mode toggle (the
moon, top right). That sets `data-theme="light"|"dark"` on
`<html>` and saves it in `localStorage` (`theme`); a small script at the top of
`<head>` re-applies it before the page draws on later visits. The colors and
picture for each are CSS variables at the top of `index.html`'s `<style>` (the
dark values appear twice: once for the device setting, once for the toggle):

| | Light (default) | Dark |
|---|---|---|
| Picture | `images/background-light.jpg` | `images/background-dark.jpg` |
| Text (Super 8 page etc.) | `#333`, the logos' dark outline (`--logo-ink`) | `#F8F1EA`, the logos' cream fill (`--logo-cream`) |
| Color while the picture loads | white | `#0f0f0f` |

**Quieter pictures** (owner's request, 2026-12-24: closer to black and
white, mountain "less eye grabbing"; he picked A, the mildest of three
strengths). Both files were squeezed toward near-black / near-white: dark =
`8 + (v - mean*0.55) * 0.50`, light = `238 + (v - 215) * 0.45` per pixel.
To try another strength, start from the originals, not these files
(`git show 6ab3f82:images/background-dark.jpg`, same for light). B was
base 10 / 245 with contrast 0.28 / 0.26; C was 11 / 249 with 0.13.

The picture covers the whole window behind every page, fixed in place while
scrolling (a `position: fixed` layer on `body::before`, since iOS ignores
`background-attachment: fixed`). It's cropped to fill the screen. Both
pictures are the same misty mountain ridge (day and night versions, from the
owner's film scans), with the main peak about a third of the way across; the
crop is anchored at 35% horizontally so phones and portrait tablets, which only
see a narrow vertical strip, keep that peak in view. Wide screens show the full
width and crop top and bottom instead. If you swap in a differently composed
picture, revisit that 35%. If a picture file is missing, that mode falls back
to its plain color. Pictures load on every visit, so keep them
around 2560px wide and ~1 MB or less — film grain compresses poorly, and
grayscale scans should be saved as single-channel JPEGs.

Text colors come from the owner's drawings (owner's request, 2026-11-09):
`--logo-ink` and `--logo-cream` are defined once at the top of the `:root`
block, and `--text-color` points at one or the other per mode. Photo
captions are always `--logo-cream`, since they sit on a dark band in both
modes.

The sidebar has no panel: its links sit directly on the background. They
are the owner's **hand-drawn words** (since 2026-12-19, see Logos), the
same cream and dark outline as the title in both modes, plus the title's
faint drop shadow. Readable over gallery photos too. Opening the menu at the top of a page slides
the content down below the links (see Sidebar), so they sit on clear
mountains there.

## Logos (title, menu, moon)

The site title, menu button and moon button are each a `.logo` holding its
frames (`.logo-frame` children, in order) stacked in one spot. Only the frame
with class `current` shows; the first frame carries it in the HTML so it shows
before any script runs. The script moves `current` back and forth through the
frames, one step every `LOGO_FRAME_MS` (500 ms): 1 2 3 2 1 2 3 … (two frames
just alternate). A device set to reduce motion (Windows "Animation effects"
off, Mac "Reduce motion") holds everything on frame 1 until the visitor
clicks **Motion** above the photos (`playDrawings()`, 2026-12-24, after the
owner's dad saw no motion on his computer). **All the drawings step together on one clock** (one
`setInterval` steps every `.logo`), so the title, menu, moon and sidebar
links wiggle in time (owner's request, 2026-12-19; until then each was
offset by a fraction of a step). Visitors with reduced motion turned on
see frame 1 held.

The title used to hold still until someone clicked the middle dot; since
2026-11-09 it plays on its own like the others (owner's request).

**The title is the home link** (owner's request, 2026-11-09). Its frames sit
in `<a href="./" class="title-link logo">` inside the `<h1 class="site-title">`
(the `.logo` class moved to the link, since the frames must be the logo's
direct children). A click handler goes home without reloading: it drops any
`#super8` etc. from the address with `history.pushState` (so Back returns to
it), calls `showCurrentPage()`, closes the sidebar if open, and scrolls to the
top (smoothly, unless reduced motion). Cmd/Ctrl/Shift/middle clicks are left
to the browser, so they open the plain `./` address in a new tab. "Home" is
Film for now; when there's a real home page, the title goes there.

**Hand-drawn frames.** The owner draws three frames per logo and uploads them
as `1`, `2`, `3` into `images/logos/title/`, `images/logos/moon/`,
`images/logos/menu/` (each folder has a README saying what to upload). The
uploads are the originals; the site uses small copies in a `site/` subfolder,
made with `tools/logo_frames.py` (needs Pillow; usage in the file): crop each to its drawing, center all three on one shared
canvas so they line up, scale (96px tall for the icons, 3× their ~28px
display; 120px for the 40px title), and save as 64-color PNGs (looks
identical, a fifth of the size). By default all frames keep one scale;
`--same-width` (used for the title) scales each to the same width instead,
since the three title drawings were made at different sizes (up to 11%) and
the word would otherwise grow and shrink. If an upload is a photo of
paper rather than a transparent drawing, make the paper transparent first.
In the HTML the frames are `<img class="logo-frame" alt="" draggable="false">`
(the button's `aria-label` names it; the title's frames have `alt` text
instead); `.icon-button img` uses `object-fit: contain`, so a non-square
drawing is fine. Logo images also have the iPhone long-press "Save image"
menu and text selection turned off (`.logo img`).

- **Moon — live (2026-11-08).** `images/logos/moon/site/1–3.png` (~1.5 KB
  each). The drawings are a cream crescent (`#F8F1EA`) with a dark `#333`
  outline on a transparent background, already clean as uploaded. The same
  files work in both modes (outline shows on light; the cream reads on
  dark), so there's no night version.
- **Title — live (2026-11-09).** `images/logos/title/site/1–3.png` (826×120,
  ~14 KB each), "nathan·reichen" hand-lettered in the same cream and dark
  outline, so again no night version. Shown 40px tall (`.site-title img`),
  shrinking on narrow phones to stay between the menu and moon buttons
  (`max-width: calc(100vw - 140px)`, `object-fit: contain`). Each frame has
  `alt="nathan·reichen"`; only the visible one is read out.
- **Menu — live (2026-11-09).** `images/logos/menu/site/1–3.png` (120×96,
  ~2 KB each), three hand-drawn bars in the same cream and dark outline;
  same scale for all frames (they differ more in width than height). Still
  turns 90° when the sidebar opens (`.menu-icon.open`), slowly and gently:
  0.6s ease-in-out (owner found the old 0.3s turn "violent" and 0.8s a
  touch slow, 2026-12-19).

- **Sidebar links — live (2026-12-19).** `images/logos/sidebar/film/1–3.png`
  ("35mm Film", 416×108), `…/super8/1–3.png` ("Super 8", 324×108) and
  `…/about/1–3.png` ("About", 263×108, added 2026-12-20),
  ~5–6 KB each, shown 36px tall. Each link is a `.logo` (class
  `sidebar-link logo`, `aria-label` names it, frames have `alt=""`), so the
  logo script animates them with the others. Made from the owner's
  **hand alphabet** (`tools/hand-alphabet/`) with `tools/drawn_words.py`.

**The hand alphabet ("Nathan Hand Alphabet").** A full set of letters,
digits and punctuation drawn to match the title (cream `#F8F1EA`, outline
`#333`), three drawings per character, made in Dec 2026 and first used for
the Seattle Summer Super 8 tape titles. A copy is in this repo at
**`tools/hand-alphabet/`** (3.5 MB, added 2026-12-19, owner's request; the
original is in the owner's Drive under Film › Nathan Hand Alphabet). Run
`python3 tools/drawn_words.py "TEXT" name …` to make a new label (e.g. an
About link); the alphabet's own `compose.py` (needs numpy) sets the words,
and its README explains sizes and animation. If the owner updates the
alphabet in Drive, refresh the copy here. Text set this way should replace typed text
in the header and sidebar (owner's request: match the title).

All the logos, the sidebar links and the tab icon are now the owner's
drawings; the SVG placeholders are gone.

Before the drawing, the title was text in Cousine, a monospace font (picked
because the owner liked how the title looked on a machine that substituted
Liberation Mono for Courier New). It was removed with the font change below;
it's in git history if ever wanted.

`images/header-name1.jpg` / `header-name2.jpg` are the old header images and
are no longer used.

## Handwritten text on the page (`drawings.js`)

`drawings.js` (repo root, since 2026-12-24) does two jobs for the main site
and the Writings pages (/ai still has its own copy of the clock):

- **The clock.** One step count drives every `.logo`, so drawings added
  later (a Super 8 title, a photo caption) join in time with the rest.
- **`drawText(element, text)`** writes any text in the owner's hand alphabet
  right on the page, three frames per word, with the same bounce and lean
  as the alphabet's `compose.py`. No image to make when words change. Size
  it in CSS with `font-size` on `.drawn` (the height from capitals' tops to
  tails' bottoms); it wraps between words, keeps a "·" with the word before
  it, and shrinks if one word is wider than its space. The real text stays
  in the page, hidden, for screen readers. If a character isn't in the
  alphabet (an accent, "|"), the whole text falls back to Instrument Sans.

Letters come from `images/alphabet/` (three sheets, ~56 KB each, plus
`letters.json`), made by `tools/alphabet_sheets.py` from
`tools/hand-alphabet/`; rerun it if the alphabet changes. Used for (all the
owner's requests, 2026-12-24): **Super 8 titles** (24px; 36px until he asked for "smaller too" the same
day) and **photo captions** (14px, `--caption-size`, the size the typed captions
were; he found 32 and 16 too big and 10 too small, so leave it at 14) and
always on **one line** (his request): on a photo too narrow for that the
text shrinks to fit, about 8px on a vertical photo on a phone. Small text is drawn with extra pixels, because he
zooms in on his phone. `drawText()`
sets `--line-width`, the text's length in ems, and the CSS divides the
caption's width by it, so it stays right when a phone is turned. They sit
tucked into the photo's lower left corner, about 7px in, 4px on phones (his
request). Each is drawn
the first time it's hovered, tapped or focused, since there are 200+). The
Writings list was handwritten for a few hours the same day; he changed his
mind, so its titles and dates are typed again.

## Fonts

One font for all typed text (some text is handwritten instead, see above;
owner's choice, 2026-11-09, "simple text
throughout"): **Instrument Sans**, regular weight only, Latin subset, bundled
as `fonts/instrument-sans-latin-400-normal.woff2` (17 KB, from the
`@fontsource/instrument-sans` npm package; SIL Open Font License in
`fonts/instrument-sans-OFL.txt`). Set once on `body`, so sidebar links,
photo captions, Super 8 titles/dates/paragraphs and the "coming soon" line
all inherit it; fallbacks are Helvetica Neue, Arial, sans-serif. It was
picked over Inter, Arimo, DM Sans, Work Sans and Geist partly because it's
narrow, so phone captions with a place ("Fall 2025 · Seattle, WA") fit on
one line more often. Nothing uses bold or italic (the sidebar links used
semibold from 2026-11-09 until they became drawings on 2026-12-19; that
file was removed); if that changes, add the matching file from the same
package rather than letting the browser fake it.
No preload: hidden captions still lay out text, so the
font is fetched early anyway.

## Browser tab (title and icon)

The tab reads "nathan·reichen". The icon is the owner's drawn "n"
(`images/logos/tab/n.png`, live 2026-11-09): cream fill, thick dark outline,
transparent background, so it reads on light and dark tabs without a
separate dark version (checked at 16 and 32px on Chrome's light, light-gray,
dark-gray and near-black tab colors). `tools/tab_icon.py` makes, at the repo
root:

- `favicon.ico` — 16, 32 and 48px, transparent, linked with
  `sizes="16x16 32x32 48x48"`. What Chrome, Edge, Firefox and Safari use.
- `apple-touch-icon.png` (180px) — the "n" on a white square with room
  around it, for iPhone home screens (iOS would fill transparency black).

The old placeholder (a Cousine "n" as `favicon.svg`) was removed; there's no
SVG icon now. If the drawing is redone, upload a new `n` and rerun the script.

## Sidebar

Links, in order: About (`#about`, added 2026-12-20, moved to the top the
same day at the owner's request; see About page picture),
35mm Film (`#film`) and Super 8 (`#super8`).
The first link said
just "Film" until 2026-11-11, renamed because Super 8 is film too (briefly
"Film Photos", then the owner chose "35mm Film" the same day; everything on
the page is from 35mm cameras). If medium-format or instant photos are ever
added, revisit the name. Film is the home page for now
(owner's request, 2026-11-06), so the old Home link (`#`) was dropped — it
showed the same page. Add Home back when there's a real home page. More pages
will be added later.

The sidebar **fades in and out in place** (opacity, 0.5s ease-in-out;
owner's request 2026-12-19, it used to slide in from the left). The closed
sidebar is `visibility: hidden` as well as transparent, so Tab goes from
the menu button straight to the page and screen readers skip its links.
The hide is delayed until the fade-out ends
(`transition: opacity 0.5s ease-in-out, visibility 0s linear 0.5s`) and
lifted at once on opening, so the fade plays both ways.

**Opening the menu slides the page down** (owner's request, 2026-11-09), so
the links sit on the mountains instead of on the first photo (dark-gray
link text over a dark photo was unreadable). `toggleSidebar()` sets
`--menu-space` to 24px below the last link (measured each time, so new
links are accounted for) and adds `body.menu-push`, which raises the Film
and About pages' top padding from 100px to that, animated with the
fade (0.5s). Only when opened within 100px of the top; further down, sliding
would just make the photos on screen jump, so the links sit over photos
there. The owner explicitly does **not** want a backdrop or a strip of
the mountain picture behind the links ("I want it to be clear").

Pages are `<main>` sections in `index.html`, switched by the URL hash in
`showCurrentPage()`: `#super8` shows Super 8, `#about` shows About; anything
else (no hash, `#`,
`#film`, the old `#photography`, typos) shows Film. The title also goes home
(see Logos).

## About page picture

The page's words are "About page coming soon." again (owner's request,
2026-12-24, later the same day), above the picture.

`<main id="about">` ends with a tiny bouncing RETO 3D portrait of the owner,
a 64px square **after** the words, like a signature (added 2026-12-24; he
chose this "sign-off" layout from six options; **keep it small**, "I don't
want to be egocentric"). His words for a few hours
that day were "Cognitive Scientist, Peer Supporter, Software engineer"
(lowercase e as he typed it), in case he wants them back. The picture always stays last. It isn't a GIF: a GIF
runs on its own timer and would drift from the drawings. It's a `.logo`
holding the shot's three frames (`images/about/portrait-1..3.jpg`, 360×556,
~20 KB each), so it steps on the same 500 ms clock as the title. The frames
came from the RETO app's MP4 he uploaded (three stills looped 1 2 3 2 at
0.25s each), with 12px trimmed off the bottom because two of them showed a
black film edge there. They load only when About is opened, and right-click
saving is off like the gallery. The `alt` is his title, "nathan·reichen".

Its **edge is wobbly, not a sharp square** (owner's request, 2026-12-24; he
chose this from three, over a drawn cream frame): each frame is cut to a
slightly different take of one rounded shape (`clip-path` on
`.portrait img:nth-child(n)`), so the edge moves with the drawings and the
picture stays put.

## Film page (photo gallery)

Lives inside `index.html` as `<main id="film">`, shown at the bare address
and at `#film` (see Sidebar). No separate HTML page, so the header and
sidebar aren't duplicated.

- Photo list: `photos.js` (`window.PHOTOS`), displayed in file order. Each
  entry is `{ src, season, year, location?, camera?, bounce? }`. `src` is a
  repo path under `images/photography/` or a full `https://` URL from an
  image host. `bounce: 3` is a RETO 3D shot (see below).
- **Drive is the source of truth** (owner's workflow since 2026-11-09). The
  owner arranges the Film Photos folder and Claude mirrors it with
  `tools/sync_film.py` (usage in the file): fetch the folder listing with
  the Drive connector, dry-run, then `--apply`, test, push. It mirrors:
  - **Order** — by file name as text, newest first. In-between numbers slot
    a file in (00211 between 00210 and 00230; 006001 after 00600).
  - **Place and camera** — `00010 Ann Arbor, MI (Pentax K1000).jpg` →
    "Fall 2025 · Ann Arbor, MI · Pentax K1000" (`location` and `camera` in
    photos.js). Both optional; nothing after the number, or the camera's own
    file name, means neither, and the caption is just season and year
    (owner chose "date + place" over place-only). Non-photo files in the
    folder (e.g. an example-name doc) are ignored.
  - **Removals** — files moved out of the folder come off the site.
  - **Renumbering** — site files are renamed to the Drive number, so
    `00450.jpg` here is always `00450 …` there.
  `tools/film-drive-files.json` links each site file to its Drive file ID
  and original camera name (so renamed files are still recognised). The
  script refuses to run if photos.js has entries with no link. New Drive
  files are only reported; add them by hand (processing below), add their
  links, and re-run.
- **Bulk rename done (2026-11-09).** Every Drive file was renamed to its
  number, renumbered by tens in the owner's order (`00010` … `02240`), plus a
  guessed place where Claude could tell: Berlin (1), Nepal (19), Japan (20),
  Michigan (6) — the four places the owner named. The other 178 (Seattle?,
  Hawaii, Glacier, Chicago, Colorado, Yellowstone, Sedona, Montreal,
  Savannah by the look of them) were left with just a number for the owner's
  pass-over. **Owner's pass-over, in progress:** so far 00010 Washington,
  00020–00040 Seattle, 00440 Michigan (Japan was wrong for it),
  00450–00940 Hawaii, 00960–00993 Michigan (01010 moved to `00993` to join
  them), 00994–01002 LA (00990, 00950 and 01040/01050 moved to `00994`,
  `00995` and `01001`/`01002` to join that group), 01060–01130 Colorado
  (spring 2021 trip) and 01681–01910 Colorado (a separate summer 2020
  trip around Lake Dillon; 01440–01520 moved to `01681`–`01689` to join
  it, along with 01670–01680, the same Lake Dillon night view),
  01140–01340 Montana, 01380 North Dakota (bison; the owner's guess at the
  badlands, could be South Dakota), 01400–01430 Chicago, 01530–01580
  Grand Tetons, 01590–01660 Yellowstone (the owner said "tetons"; the
  geysers and hot springs are Yellowstone, so Claude split them),
  01920–02020 Sedona, AZ (the owner first said Colorado for 01690–01930;
  asked, 01920–01930 were Sedona), 02030–02120 Toronto, 02190–02210 North
  Carolina (not Savannah). Places the owner doesn't know are "USA":
  01350–01370, 01390, 02130, 02230–02240. **Every photo now has a place**
  (2026-11-09).
- **Keep trips together** (owner's request, 2026-11-09). The order came
  from when rolls were developed, so one trip can be split across rolls.
  When the same place shows up in two runs from about the same time,
  rename the smaller run in Drive with in-between numbers so it sits next
  to the larger run (on the side it came from), then sync. Done so far:
  Colorado 01020/01030 → `01083`/`01086` and 01440–01520 →
  `01681`–`01689`, Michigan 02220 → `02185` and 01010 → `00993`, LA 00990
  → `00994`. Same
  place a year or so apart is a different trip; leave it. A Google Doc named `00000 Michigan (Pentax K1000)` at the top
  of the folder shows the format and explains it; the sync script ignores
  non-photo files. The original camera file names are kept in
  `tools/film-drive-files.json` (`original`).
- Current contents: 195 film photos and 29 RETO "3D" clips (imported
  2026-11-06 as 231 photos + 29 clips; the owner has since moved 36 stills
  out of Film Photos, 29 of them into "Reto Image Stills").
- Site copies are made from the Drive originals: EXIF rotation baked in
  (00780–00810 were stored sideways with a rotate flag), long edge 1600px,
  progressive JPEG quality 80, metadata stripped (~330 KB each) **except
  the colour profile**: some 3D-camera stills are Display P3 (29 were; 4
  remain on the site, by today's numbers: 00130, 00210, 00270, 00390) and must
  keep their ICC profile, or browsers read them as sRGB and they look ~13%
  less saturated (fixed 2026-11-09; they had been stripped). Files
  without a profile, or with plain sRGB, need nothing. RETO
  shots are three 1080px JPEGs each (~100 KB, see below).
- Captions: season + year from each photo's Google Takeout date (read in
  Ann Arbor time; for some scans that may be the upload date, so the owner
  may ask for corrections), plus the place from the Drive file name.
  Dates aren't in the Drive names: correct them by editing `season`/`year`
  in photos.js, and the sync keeps the edit. Corrected so far: 00450 and
  00460 Spring 2024 → Summer 2021 (Hawaii, re-uploaded later). The
  "Film captions" Google Sheet from 2026-11-06 is superseded by the Drive
  names.
- **Labels above the photos** (owner's request, 2026-12-24; he chose the
  fold-out from four ideas, with "a small caret that moves" instead of the
  word "Sort", and "a line separates motion and the locations"). A small
  caret under the title opens to **Motion**, a line, then the places. Each
  shows only its photos, at its own address (`#motion`, `#grand-tetons`);
  clicking it again, or the title, shows them all. The list builds itself
  from `photos.js`: Motion is every `bounce` shot; a place needs at least 3
  photos (`PLACE_MINIMUM`), and "USA" (unknown) is left out. The caret is
  his alphabet's "v" flattened and the line is his menu bars stretched
  (`tools/gallery_marks.py` → `images/logos/gallery/`), on the shared clock.
  Cameras can become a third group here once he says which took what.
- 2-column grid of square cells spanning the full window width.
  `--photo-spacing` (20px) sets the gap between cells and the
  left/right/bottom margins alike. Each photo is fitted uncropped and
  centered in its square, long edge filling it, so vertical and horizontal
  photos show at the same size (the short side gets white space). Photos load
  8 at a time as the bottom nears the screen (`PHOTOS_PER_BATCH`).
- Caption ("Fall 2024 · Ann Arbor, MI") fades in on hover, on keyboard focus,
  or on tap for touch screens. Hover and tap count only on the photo itself
  (`.photo-frame`), not the blank part of its square cell — hovering beside a
  photo used to bring up its caption. A photo whose `src` fails to load is dropped
  from the grid and logged to the console.
- **RETO 3D shots bounce on the drawings' clock** (owner's request,
  2026-12-24: "the same cadence as my text"). Each was a video looping three
  stills 1 2 3 2 at 0.1s; now it's the three stills themselves (`00060.jpg`,
  `00060-2.jpg`, `00060-3.jpg`) stacked as a `.logo`, so `drawings.js` steps
  all 29 with the title every 500 ms. `tools/reto_frames.py` makes the
  stills from the RETO app's clip. Reduced motion holds the first still. A
  still that fails to load is tried once more, then skipped, and the photo
  bounces between the rest (before, one missing still froze it). The
  videos were removed from the site (originals are in Drive; the graded
  videos are in git at `feb064f`).
- **The multi-frame photos bounce too** (owner's requests, 2026-12-24):
  00010–00040 (four in a row), 00400–00420 (2×2 grids), 00430 (two side by
  side) and 00440 (a golf swing in eight). Each was one scan; now it's that
  many stills (`bounce: 4`, 2 or 8), stepping forward and back on the same
  clock. That's every multi-frame photo in the gallery, checked by eye.
  `tools/strip_frames.py` cuts them from the 3000px Drive scans, lines them
  up on the main subject (the shop's roof, the bank, the boat, the rider),
  crops to the shared area and evens out the brightness; the exact settings
  are in its docstring. The old strips are in git at `f63a89e`.
  A bouncing shot's first still is asked for as `NAME.jpg?bounce=N`: phones
  that had the old picture saved under the same name showed it as frame 1 and
  stretched the others to its shape (the owner caught it on the cyclists).
- **Every photo was graded** (owner's request, 2026-12-24): scanner haze,
  color casts and underexposure fixed one photo at a time, 128 of 195
  stills and 20 of 29 RETO shots changed (commit `2ed73b1`; the ungraded
  files are in git just before it). The Drive originals are untouched, so a
  photo re-made from Drive needs its grade redone.
- Casual saving is off over photos and clips (owner's request): no
  right-click or Android long-press menu (a `contextmenu` handler on the
  grid), no dragging a photo out, and no iPhone long-press "Save to Photos"
  (`-webkit-touch-callout: none`). Right-click elsewhere on the page works
  normally. This is only a speed bump — screenshots, developer tools, and
  the public repo still give access to the files; a baked-in watermark is
  the only thing that would travel with a download.
- The menu and moon buttons are `position: fixed` so they stay reachable
  while scrolled down the gallery.

### Where the photos come from (Google Drive)

In the owner's Drive, under **Film**:

- **Film Photos** — the originals from a Google Photos Takeout, renamed
  `NNNNN original-name` (5 digits, newest first, counting by tens).
  Photos and clips only, one file per photo.
- **Film Photos – Takeout data** — the Takeout `.supplemental-metadata.json`
  files (dates, etc.) moved out of the way.
- **Reto Image Stills** — RETO 3D stills the owner took off the site
  (2026-11-09). Anything moved out of Film Photos should come off the site.
- All 41 originals that had an `-edited` copy were moved to the Drive trash
  (2026-11-09, owner's request: no duplicates), so Film Photos holds one
  file per photo: the `-edited` one where it exists (which the site already
  used). 14 were only un-rotated versions; 27 also lacked Google Photos
  colour/crop edits. The owner may rename files while re-sorting (e.g.
  `006001 RETO-…mp4`, formerly 00070), so match by Drive file ID, not name.
- **Film Favorites** — the owner's picks (empty so far; what favorites do
  on the site is undecided).

## Super 8 page (YouTube projects)

`<main id="super8">`, shown at `#super8`. **One film per screen** (owner's
request, 2026-12-24: seeing two at once "is bad"): each `.video-project`
fills the window with its film centered, scrolling snaps from one to the
next (`html.paged`, only set on this page), and `fadeFilms()` ties each
film's opacity to how much of the screen it fills, so one is gone before
the other appears. A dot per film at the right edge shows where you are and
jumps when clicked. Films shrink on short windows so the title always fits.
Opening the menu slides the film on screen below the links
(`--film-shift`), at any scroll position. Each has the embedded YouTube
video (column max 960px), then title, when/where (same
format as the photo captions), and a paragraph. No separate "Watch on
YouTube" link (owner's call) — the player's title and logo click through.

- Project list: `super8.js` (`window.SUPER8`), shown in file order. Each entry
  is `{ youtube, title?, season?, year?, location?, blurb?, ratio? }`.
  `youtube` takes any YouTube link or a bare 11-character ID. With no
  `title` (both films have one: "Seattle Summer '25 on Super 8" and "Crete,
  Greece on Super 8", with the comma, 2026-12-24; use a straight ', the
  alphabet has no curly one), the page shows the video's own YouTube title (owner's choice,
  2026-11-21), read from the player (`getVideoData().title`) once it loads;
  the heading stays hidden until then. This sandbox can't reach YouTube,
  so the real title can't be checked from here. In `blurb`, a
  blank line (`\n\n`) starts a new paragraph. `ratio: '4 / 3'` makes the frame
  4:3 for videos uploaded without side bars (default 16:9). Empty list shows
  "Super 8 films coming soon."
- Players use YouTube's IFrame API (`https://www.youtube.com/iframe_api`,
  loaded only when the page is opened) on `youtube-nocookie.com`. Each player
  is created when its video comes within 600px of the screen. Videos autoplay
  **muted** (browsers block autoplay with sound; the player's own button
  unmutes), loop, and only play while at least half is on screen — they
  pause when scrolled away or when switching to Film. With reduced motion on
  they never autoplay.
- Testing: this sandbox can't reach YouTube, so tests stub
  `iframe_api` with a fake `YT.Player` that records play/pause calls.

## Gotchas

- **Pages deploys sometimes time out on GitHub's side.** Since the photo
  import (2026-11-06), about half the "pages build and deployment" runs
  fail after 10 minutes in the deploy job with `Current status:
  syncing_files` → `Timeout reached, aborting!`. The build is fine; the
  site just keeps serving the previous version. Re-running the failed job
  has worked every time so far (about a minute). After pushing, check the
  run actually succeeded before telling the owner a change is live.
  Also check the run's commit (`head_sha`) is the one you pushed: on
  2026-11-11 a run started 3 seconds after a push was labelled with the
  previous commit, so the new change may not have been built. If that
  happens, the next push builds the latest `main`.

- Git LFS does not work for site images — GitHub Pages serves the LFS pointer
  file, not the image.

- Keep all page assets on relative or `https://` URLs. Any `http://` asset
  triggers a mixed-content warning even when the page itself is served over
  HTTPS. (Currently clean.)

## Bachelor party page (`bachelor/`)

`bachelor/index.html` is a private, password-gated page for a friend's
bachelor party (added 2026-12-04, owner's request). It is styled like this
site (same background, font and hand-drawn title) and holds the real page
encrypted (AES-GCM, PBKDF2 key), so nothing readable sits in the public repo.
The password and the twelve per-round code words are known only to the owner;
**never commit them, the elimination order, or the unencrypted page**. The
page can't be edited in place: changes mean rebuilding it from its unencrypted
source, which isn't in this repo. `noindex` keeps it out of search engines,
and nothing on the main site links to it.

## Lead cockpit (`lease/`)

`lease/index.html` is only a doorway (added 2026-12-20, owner's request): it
redirects to the owner's lead cockpit, a Google Apps Script web app owned by
his outreach Google account and deployed with "Who has access: Only myself",
so Google sign-in is the lock. The page holds **no lead data** and no secret;
its only setting is `COCKPIT_URL` (the script's `/exec` address). The script
source lives outside this public repo (owner's project files and Drive), since
it can send email and edit his lead tracker. `noindex` and `no-referrer` are
set, and nothing on the main site links to it. Never commit lead data or a
copy of the script here.

## /ai page (`ai/`)

`ai/index.html`, live at nathanreichen.com/ai (added 2026-12-21, owner's
request), in the spirit of Derek Sivers' sive.rs/ai: how AI is and isn't
used on the site, so the blog (next) can link to it. Same background,
light/dark (reads the main site's saved `theme`), font and drawn title
(home link) as the main site, plus a heading "AI" drawn in the hand
alphabet (`images/logos/headings/ai/`, made with `tools/drawn_words.py
--into headings "AI" ai`). The drawings step together on one clock like
the main site. The body is only the owner's words, verbatim (updated 2026-12-21, his
text): "AI was used in the coding and deployment of this website, but all
writing is my own. Occasionally I'll use AI for minor grammatical edits,
instructing it to preserve the actual meaning of the writing. I'll also use
AI as a sparring thought partner to work through ideas." then, as its own
paragraph, "We write so we know what we think. It's the effort of writing
that makes it worthwhile." Not in the sidebar (owner didn't ask); the
blog will link to it.

## Writings (`writings/`)

`writings/index.html` lists Nathan's pieces (added 2026-12-21, owner's
request); each piece is a folder `writings/<slug>/` holding **`paper.md`**
(the text, in Markdown) and `index.html` (the page that shows it, the same
copy in every folder). Same background, light/dark, font, drawn title (home
link) and one-clock drawings as /ai. The heading is "Writings" in the hand
alphabet (`images/logos/headings/writings/`); the sidebar link is the same
word (`images/logos/sidebar/writings/`), last in the sidebar, and goes to
the separate page rather than a `#hash` section.

**Menu and moon on these pages** (fixed 2026-12-24; the owner reported the
menu vanishing on Writings). They come from `site-header.js` and
`site-header.css` at the repo root, which add the same two buttons and
sidebar as the main site: the script goes first in `<body>`, the stylesheet
in `<head>`. `index.html` still has its own copy of the menu, so **a
sidebar link added or changed there must also be changed in `LINKS` in
`site-header.js`**. Opening the menu at the top slides the page down below
the links, like the main site; partway down a piece on a phone or tablet,
where the links would land on the text, the text fades to 12% while the
menu is open (no backdrop, per the owner's "I want it to be clear"). /ai
doesn't use this yet.

**Markdown so the owner can edit on GitHub** (owner's choice, 2026-12-21).
He edits `paper.md` in github.com's editor and commits; no build step.
`writings/writings.js` holds the list (`window.WRITINGS`, folder names,
newest first) and a small renderer that both pages call: `showWritingList()`
fetches each piece's `paper.md` for the list's title and date, and
`showPaper()` fills `<article id="paper">` from the `paper.md` beside it.
`paper.md` starts with a header (`title:`, `date:` and optional
`edited:` between `---` lines; dates written like "Nov 9, 2020"), then the text. Supported Markdown, kept small on purpose: blank
line = new paragraph, `## Heading`, `*italic*`. A heading named Works
Cited, Works Consulted, Sources, References or Bibliography starts the
sources list (smaller, hanging indent). Nothing else (no bold, links or
lists); extend the renderer if the owner needs more. To add a piece: new
folder with a copy of an existing piece's `index.html` and a new
`paper.md`, then add the folder name to `WRITINGS`.

Pieces come from the owner's **Writing Samples** folder in his Drive
(nathanreichen@gmail.com, under Career). Put his text in exactly as
written: keep his title, citations and works cited; fix plain typos only
and record each one here. Show only the date, no class, professor or
school (owner's request, 2026-12-21). No blurb unless he writes one. Book
and journal titles are italic, so the piece pages also load
`fonts/instrument-sans-latin-400-italic.woff2` (same @fontsource package
as the regular weight). Once a piece is on the site, `paper.md` is the
master copy: the owner may edit it directly, so read it before changing
anything and don't re-import from Drive over his edits.

- **Scope Insensitivity & Existential Risk** (`scope-insensitivity/`),
  PHIL 250, Fall 2020. Replaced 2026-12-21 with the owner's own revision
  from his Drive doc "02 - PHIL 250 Paper, Scope Insensitivity and
  Existential Risk (2020)" (he rewrote parts himself). On his explicit asks
  in that doc, Claude fixed the Bostrom quote (10¹⁶, checked against the
  paper), redid the Works Cited/Consulted in MLA, and made small grammar
  fixes without changing meaning. The QUESTION prompt line is left off the
  site (his comment). Dated "Nov 9, 2020" (when written) with `edited: Dec 21, 2026`;
  the list shows only the original date, the paper page shows
  "Nov 9, 2020 · Edited Dec 21, 2026" (owner's choice, 2026-12-21).
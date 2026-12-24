// Nathan's drawings: the clock that makes them all wiggle together, and
// drawText(), which writes any text in his hand alphabet.
(function() {
    const home = new URL('./', document.currentScript.src).href;

    // ---- One clock for every drawing ----
    // A drawing is a .logo holding its frames (.logo-frame) in one spot; only
    // the .current one shows. All of them take their frame from the same step
    // count: 1 2 3 2 1 2 3 … (two frames just alternate), one step every
    // LOGO_FRAME_MS. Drawings added later join in time with the rest.
    // Visitors who ask their device to reduce motion see frame 1 held, until
    // they ask for motion here (playDrawings).
    const LOGO_FRAME_MS = 500;
    let step = 0;

    function showFrame(logo) {
        const frames = logo.querySelectorAll(':scope > .logo-frame');
        if (frames.length < 2) return;
        const last = frames.length - 1;
        const position = step % (2 * last);
        const index = position <= last ? position : 2 * last - position;
        frames.forEach(function(frame, number) {
            frame.classList.toggle('current', number === index);
        });
    }

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    let askedToPlay = false;
    let clock = null;

    function showAllFrames() {
        document.querySelectorAll('.logo').forEach(showFrame);
    }

    function startOrStop() {
        const play = askedToPlay || !reducedMotion.matches;
        if (play && !clock) {
            clock = setInterval(function() {
                step += 1;
                showAllFrames();
            }, LOGO_FRAME_MS);
        } else if (!play && clock) {
            clearInterval(clock);
            clock = null;
            step = 0;
            showAllFrames();
        }
    }

    // Older Safari has no addEventListener here
    if (reducedMotion.addEventListener) reducedMotion.addEventListener('change', startOrStop);
    startOrStop();

    // Play even with reduced motion on, for a visitor who clicks "Motion"
    window.playDrawings = function(on) {
        askedToPlay = on;
        startOrStop();
    };

    // ---- Text in the hand alphabet ----
    // Letters come from the sheets in images/alphabet/ (made by
    // tools/alphabet_sheets.py). Like the alphabet's own compose.py, each
    // letter bounces off the line, leans and changes size a little, always
    // the same way for the same text. The numbers below are in the units of
    // the alphabet's full-size canvas.
    const BAND_TOP = 15, BAND_HEIGHT = 425;  // the slice on the sheets
    const SHEET_HEIGHT = 108;                // that slice, in sheet pixels
    const BASELINE = 330 - BAND_TOP;
    const TRACKING = -4, SPACE = 87, SIDE = 12;

    const style = document.createElement('style');
    style.textContent =
        // The real words, for screen readers, search engines and copying
        '.drawn-words{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}' +
        // The drawing. Its font-size is the height of a line of letters, from
        // the top of the capitals to the bottom of the tails.
        '.drawn{display:flex;flex-wrap:wrap;font-size:36px;line-height:1;column-gap:' +
            ((SPACE - 2 * SIDE) / BAND_HEIGHT).toFixed(3) + 'em;-webkit-user-select:none;user-select:none}' +
        '.drawn .logo{flex:none}' +
        '.drawn canvas{display:block;height:1em}';
    document.head.appendChild(style);

    let alphabet = null;
    function loadAlphabet() {
        if (!alphabet) {
            alphabet = Promise.all([
                fetch(home + 'images/alphabet/letters.json').then(function(response) {
                    if (!response.ok) throw new Error('letters.json: ' + response.status);
                    return response.json();
                }),
            ].concat([1, 2, 3].map(function(number) {
                const sheet = new Image();
                sheet.src = home + 'images/alphabet/' + number + '.png';
                return sheet.decode().then(function() { return sheet; });
            }))).then(function(loaded) {
                return { letters: loaded[0], sheets: loaded.slice(1) };
            });
        }
        return alphabet;
    }

    // Fetch the letters ahead of time, so the first drawText() is instant
    window.loadAlphabet = loadAlphabet;

    // Random-looking numbers that are the same every time for the same text
    function randomFrom(text) {
        let seed = 2166136261;
        for (let i = 0; i < text.length; i++) {
            seed = Math.imul(seed ^ text.charCodeAt(i), 16777619);
        }
        function next() {
            seed = (seed + 0x6D2B79F5) | 0;
            let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
            t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        }
        // Bell-shaped, kept within limit
        return function(spread, limit) {
            const bell = Math.sqrt(-2 * Math.log(1 - next())) * Math.cos(2 * Math.PI * next());
            return Math.max(-limit, Math.min(limit, bell * spread));
        };
    }

    function drawWord(word, random, letters, sheets, pixelHeight) {
        let x = SIDE;
        const layout = [];
        Array.from(word).forEach(function(char) {
            if (/\s/.test(char)) {
                x += SPACE;
                return;
            }
            const letter = letters[char];
            const spot = {
                letter: letter, x: x,
                size: 1 + random(0.025, 0.05),
                lean: random(1.8, 4) * Math.PI / 180,
                up: random(6.5, 13),
                shakeX: random(1.2, 3), shakeY: random(1.2, 3),
            };
            x += letter.full * spot.size + TRACKING + random(3, 9);
            layout.push(spot);
        });
        const width = x - TRACKING + SIDE;
        const scale = pixelHeight / BAND_HEIGHT;

        const logo = document.createElement('span');
        logo.className = 'logo';
        sheets.forEach(function(sheet, frame) {
            const canvas = document.createElement('canvas');
            canvas.className = 'logo-frame' + (frame === 0 ? ' current' : '');
            canvas.width = Math.ceil(width * scale);
            canvas.height = pixelHeight;
            canvas.style.width = (canvas.width / pixelHeight).toFixed(3) + 'em';
            const pen = canvas.getContext('2d');
            pen.imageSmoothingQuality = 'high';
            layout.forEach(function(spot) {
                // Lean around the point where the letter meets the line
                pen.setTransform(scale, 0, 0, scale, 0, 0);
                pen.translate(spot.x + spot.shakeX * (frame - 1) + spot.letter.full * spot.size / 2,
                    BASELINE + spot.up + spot.shakeY * (frame - 1));
                pen.rotate(spot.lean);
                pen.scale(spot.size, spot.size);
                pen.drawImage(sheet, spot.letter.x, spot.letter.y, spot.letter.w, SHEET_HEIGHT,
                    -spot.letter.full / 2, -BASELINE, spot.letter.full, BAND_HEIGHT);
            });
            logo.appendChild(canvas);
        });
        showFrame(logo);
        return logo;
    }

    // Write text into element in the hand alphabet. Size it in CSS with
    // font-size on ".drawn" inside the element. Long text wraps between
    // words. If a character isn't in the alphabet (an accent, say), or the
    // letters can't load, the text shows in the site's normal font.
    window.drawText = function(element, text) {
        text = String(text || '').trim();
        const words = document.createElement('span');
        words.className = 'drawn-words';
        words.textContent = text;
        element.replaceChildren(words);
        if (!text) return Promise.resolve();

        const plain = text.replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D]/g, '"')
            .replace(/[\u2013\u2014]/g, '-');
        return loadAlphabet().then(function(loaded) {
            const missing = Array.from(plain.replace(/\s/g, '')).filter(function(char) {
                return !loaded.letters[char];
            });
            if (missing.length) throw new Error('not in the alphabet: ' + missing.join(' '));

            const drawn = document.createElement('span');
            drawn.className = 'drawn';
            drawn.setAttribute('aria-hidden', 'true');
            element.appendChild(drawn);
            const size = parseFloat(getComputedStyle(drawn).fontSize) || 36;
            // Small text gets extra pixels, so it stays sharp when someone
            // zooms in on a photo
            const pixelHeight = Math.max(48,
                Math.round(size * Math.min(3, Math.max(2, window.devicePixelRatio || 1))));
            const random = randomFrom(plain);
            // A "·" stays with the word before it, never alone on a line
            plain.split(/\s+(?!·)/).forEach(function(word) {
                drawn.appendChild(drawWord(word, random, loaded.letters, loaded.sheets, pixelHeight));
            });

            // The whole text's width on one line, in ems, for CSS that wants
            // it to fit on one (the photo captions)
            const gap = (SPACE - 2 * SIDE) / BAND_HEIGHT;
            const width = Array.from(drawn.children).reduce(function(total, word) {
                return total + parseFloat(word.firstChild.style.width);
            }, gap * (drawn.children.length - 1));
            drawn.style.setProperty('--line-width', width.toFixed(3));

            // Shrink the text if its longest word is wider than the space
            const widest = Math.max.apply(null, Array.from(drawn.children, function(word) {
                return word.scrollWidth;
            }));
            if (drawn.clientWidth && widest > drawn.clientWidth) {
                drawn.style.fontSize = Math.floor(size * drawn.clientWidth / widest * 10) / 10 + 'px';
            }
        }).catch(function(error) {
            console.warn('Showing "' + text + '" in the normal font:', error);
            element.textContent = text;
        });
    };
})();

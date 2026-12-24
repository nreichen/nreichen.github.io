// Writings: Nathan's pieces, newest first. Each one is a folder in
// writings/ holding paper.md (the text, in Markdown) and index.html (a copy
// of the page that shows it). To add a piece, add its folder name here.
window.WRITINGS = [
    'scope-insensitivity',
];

// ---- Reading paper.md ----
// A paper.md starts with a small header between two --- lines:
//     ---
//     title: The title
//     date: Nov 9, 2020
//     edited: Dec 21, 2026      (optional; shown on the piece's page only)
//     ---
// then the text. Markdown kept deliberately small:
//   - a blank line starts a new paragraph (lines in between join up)
//   - "## Heading" is a heading
//   - *words* are italic
// A heading named Works Cited, Works Consulted, Sources, References or
// Bibliography starts the sources list, set smaller with hanging indents.
(function() {
    const SOURCE_HEADINGS = /^(works cited|works consulted|sources|references|bibliography)$/i;

    function escapeHtml(text) {
        return text.replace(/&/g, '&amp;').replace(/</g, '&lt;')
            .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function inline(text) {
        return escapeHtml(text).replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
    }

    function parse(markdown) {
        const meta = {};
        let body = markdown.replace(/\r\n?/g, '\n');
        const header = body.match(/^---\n([\s\S]*?)\n---\n?/);
        if (header) {
            header[1].split('\n').forEach(function(line) {
                const at = line.indexOf(':');
                if (at > 0) meta[line.slice(0, at).trim()] = line.slice(at + 1).trim();
            });
            body = body.slice(header[0].length);
        }

        let html = '';
        let inSources = false;
        body.split(/\n\s*\n/).forEach(function(block) {
            const text = block.trim().replace(/\s*\n\s*/g, ' ');
            if (!text) return;
            const heading = text.match(/^##\s+(.*)$/);
            if (heading) {
                if (SOURCE_HEADINGS.test(heading[1].trim()) && !inSources) {
                    html += '<div class="sources">';
                    inSources = true;
                }
                html += '<h2>' + inline(heading[1]) + '</h2>';
            } else {
                html += '<p>' + inline(text) + '</p>';
            }
        });
        if (inSources) html += '</div>';
        return { meta: meta, html: html };
    }

    function load(url) {
        return fetch(url, { cache: 'no-cache' }).then(function(response) {
            if (!response.ok) throw new Error(url + ': ' + response.status);
            return response.text();
        }).then(parse);
    }

    // A piece's page: fill <article id="paper"> from paper.md beside it
    window.showPaper = function() {
        const article = document.getElementById('paper');
        load('paper.md').then(function(paper) {
            document.title = (paper.meta.title || '') + ' · nathan·reichen';
            article.innerHTML =
                (paper.meta.date || paper.meta.edited ? '<p class="paper-date">' +
                    [paper.meta.date ? escapeHtml(paper.meta.date) : '',
                     paper.meta.edited ? 'Edited ' + escapeHtml(paper.meta.edited) : '']
                        .filter(Boolean).join(' · ') + '</p>' : '') +
                (paper.meta.title ? '<h1>' + inline(paper.meta.title) + '</h1>' : '') +
                paper.html;
        }).catch(function(error) {
            console.error('Could not load the paper', error);
        });
    };

    // The Writings page: one entry per piece, title and date from its
    // paper.md, written in the hand alphabet (drawings.js)
    window.showWritingList = function() {
        const list = document.getElementById('writingList');
        Promise.all(window.WRITINGS.map(function(slug) {
            return load(slug + '/paper.md').then(function(paper) {
                const item = document.createElement('li');
                const link = document.createElement('a');
                link.href = encodeURI(slug) + '/';
                item.appendChild(link);
                drawText(link, (paper.meta.title || slug).replace(/\*/g, ''));
                if (paper.meta.date) {
                    const date = document.createElement('span');
                    date.className = 'writing-meta';
                    item.appendChild(date);
                    drawText(date, paper.meta.date);
                }
                return item;
            }).catch(function(error) {
                console.error('Could not load', slug, error);
                return '';
            });
        })).then(function(items) {
            list.replaceChildren.apply(list, items);
        });
    };
})();

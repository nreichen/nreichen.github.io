// Menu (top left) and night mode button (top right) for the pages outside
// index.html, such as writings/ and each piece in it. Put this first in
// <body>, with site-header.css in <head>:
//     <script src="../site-header.js"></script>
// index.html has its own copy of the menu, so a link added or renamed there
// needs the same change in LINKS below.
(function() {
    // The site's top folder, worked out from this file's own address, so
    // the same file works from any folder
    const script = document.currentScript;
    const home = new URL('./', script.src).href;

    // Same order as the sidebar in index.html. "drawing" is the folder in
    // images/logos/sidebar/ holding the three hand-drawn frames.
    const LINKS = [
        { label: 'About', address: '#about', drawing: 'about' },
        { label: '35mm Film', address: '#film', drawing: 'film' },
        { label: 'Super 8', address: '#super8', drawing: 'super8' },
        { label: 'Writings', address: 'writings/', drawing: 'writings' },
    ];

    function frames(folder) {
        return [1, 2, 3].map(function(number) {
            return '<img class="logo-frame' + (number === 1 ? ' current' : '') + '" src="' +
                home + 'images/logos/' + folder + '/' + number + '.png" alt="" draggable="false">';
        }).join('');
    }

    script.insertAdjacentHTML('beforebegin',
        '<button id="themeToggle" class="icon-button theme-toggle logo" type="button" aria-label="Night mode" aria-pressed="false">' +
            frames('moon/site') + '</button>' +
        '<button id="menuIcon" class="icon-button menu-icon logo" type="button" aria-label="Menu" aria-expanded="false">' +
            frames('menu/site') + '</button>' +
        '<nav id="sidebar" class="sidebar"><div class="sidebar-content">' +
            LINKS.map(function(link) {
                return '<a href="' + home + link.address + '" class="sidebar-link logo" aria-label="' + link.label + '">' +
                    frames('sidebar/' + link.drawing) + '</a>';
            }).join('') +
        '</div></nav>');

    // ---- Menu ----
    const menuIcon = document.getElementById('menuIcon');
    const sidebar = document.getElementById('sidebar');
    let isOpen = false;

    function toggleSidebar() {
        isOpen = !isOpen;
        menuIcon.setAttribute('aria-expanded', isOpen);
        if (isOpen) {
            const links = sidebar.querySelectorAll('.sidebar-link');
            const lastLinkBottom = links[links.length - 1].getBoundingClientRect().bottom;
            document.documentElement.style.setProperty('--menu-space', Math.ceil(lastLinkBottom + 24) + 'px');
        }
        // Only near the top: further down, sliding would make the page jump
        document.body.classList.toggle('menu-push', isOpen && window.scrollY < 100);
        sidebar.classList.toggle('open', isOpen);
        menuIcon.classList.toggle('open', isOpen);
        fadeTextUnderLinks();
    }

    // Fade the page's text while the open links sit on top of it: only when
    // the text reaches across to the links (narrow screens), and not at the
    // top of the page, where the text has slid down out of their way
    function fadeTextUnderLinks() {
        let over = false;
        if (isOpen && !(document.body.classList.contains('menu-push') && window.scrollY < 24)) {
            const main = document.querySelector('main');
            const textLeft = main.getBoundingClientRect().left + parseFloat(getComputedStyle(main).paddingLeft);
            const linksRight = Math.max.apply(null, Array.from(sidebar.querySelectorAll('.sidebar-link'), function(link) {
                return link.getBoundingClientRect().right;
            }));
            over = textLeft < linksRight + 10;
        }
        document.body.classList.toggle('menu-over-text', over);
    }

    window.addEventListener('scroll', function() {
        if (isOpen) fadeTextUnderLinks();
    }, { passive: true });
    window.addEventListener('resize', fadeTextUnderLinks);

    menuIcon.addEventListener('click', toggleSidebar);
    sidebar.querySelectorAll('.sidebar-link').forEach(function(link) {
        link.addEventListener('click', function() {
            if (isOpen) toggleSidebar();
        });
    });

    // ---- Night mode, saved under the same name as the main site's ----
    const themeToggle = document.getElementById('themeToggle');
    const deviceDark = window.matchMedia('(prefers-color-scheme: dark)');

    function isDarkMode() {
        const chosen = document.documentElement.dataset.theme;
        return chosen ? chosen === 'dark' : deviceDark.matches;
    }

    function updateThemeToggle() {
        themeToggle.setAttribute('aria-pressed', isDarkMode());
    }

    themeToggle.addEventListener('click', function() {
        const theme = isDarkMode() ? 'light' : 'dark';
        document.documentElement.dataset.theme = theme;
        try {
            localStorage.setItem('theme', theme);
        } catch (e) {}
        updateThemeToggle();
    });

    // Coming back with the Back button can restore the page as it was left;
    // pick up a light/dark choice made on another page since
    window.addEventListener('pageshow', function(event) {
        if (!event.persisted) return;
        try {
            const saved = localStorage.getItem('theme');
            if (saved === 'light' || saved === 'dark') document.documentElement.dataset.theme = saved;
        } catch (e) {}
        updateThemeToggle();
    });

    deviceDark.addEventListener('change', updateThemeToggle);
    updateThemeToggle();
})();

// Super 8 projects for the Super 8 page, shown top-to-bottom in this order.
// Each one is an embedded YouTube video (autoplays muted while on screen),
// with a title, when it was shot, and a paragraph about it. Visitors get to
// YouTube through the player itself.
//
// To add a project, add an entry below:
//   youtube   any YouTube link (youtu.be/…, youtube.com/watch?v=…) — required
//   title     optional; without one, the page shows the video's own
//             title from YouTube
//             (either way it's written in Nathan's hand alphabet)
//   season, year, location   optional, shown under the title like the
//             photo captions ("Summer 2023 · Ann Arbor, MI")
//   blurb     optional paragraph; a blank line starts a new paragraph
//   ratio     optional, e.g. '4 / 3' if the video is 4:3 (Super 8's shape)
//             and was uploaded without black bars on the sides
window.SUPER8 = [
    {
        youtube: 'https://youtu.be/0wWNfqaJPnk',
        title: "Seattle Summer '25 on Super 8",
    },
    {
        youtube: 'https://youtu.be/oFkHPYYVwRY',
        title: 'Crete, Greece on Super 8',
        // season/year/location and blurb to come
    },
    // {
    //     youtube: 'https://youtu.be/VIDEO_ID',
    //     title: 'Project title',
    //     season: 'Summer', year: 2023, location: 'Ann Arbor, MI',
    //     blurb: 'A paragraph about the project.\n\nA second paragraph.',
    // },
];

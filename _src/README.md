# How this site is built

The site is plain HTML: one folder per page (`/about/index.html`, `/features/dutch-lessons/index.html`, ...).
Those files are generated. Don't edit them by hand; edit the sources here and rebuild.

- `pages/` — the page designs, copied from the Plofio design canvas
- `features.json` — the one list of features (name, one-liner, icon, URL). It fills the menu,
  the footer, the features page, the home grid and every "Keep going" block.
- `images.json` — maps canvas image ids to the files in `/assets/img/`
  A wide screenshot is unreadable on a phone: give it a close-up with
  `<picture><source media="(max-width:640px)" srcset="/_blob/<id>">...</picture>`
- `build.py` — turns the above into the finished pages, `404.html` and `sitemap.xml`
- `talk-demo.json` — the example call on Home and Talk with Plofje: the lines, their English and
  the time of every word in `/assets/audio/talk-with-plofje-demo.mp3`. Other words need a new
  recording and new times. Plofje speaks with the Gemini voice Leda, the learner with Puck.

Rebuild after any change:

    python3 _src/build.py

Shared styles are in `/assets/css/site.css`, the menu script in `/assets/js/site.js`.
GitHub Pages skips this `_src` folder, so none of it is published.

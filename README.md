# Wu Peiye — Data Science Portfolio

Source of my portfolio site, published with GitHub Pages.

- **Live site:** https://genius-wup.github.io/portfolio
- **Semester project repository:** https://github.com/genius-Wup/jade-arena-cheater-detection

## What is here

| Path | Purpose |
|---|---|
| `index.html` | One-page portfolio: work, approach, 200-word reflection, contact |
| `projects/jade-arena-cheater-detection.html` | Case study of the CISC7204 semester project |
| `assets/css/style.css` | Design system, light and dark themes, print styles |
| `assets/js/main.js` | Theme toggle, theme-aware figures, scroll reveal |
| `assets/img/` | Two data figures (light and dark variants), favicon |
| `tools/make_figures.py` | Regenerates the figures from the project datasets |

## How it is built

Hand-written HTML and CSS, no framework, no build step, no trackers, no external fonts or
scripts. Everything is served as static files, so it works offline and loads in one request
round-trip per file.

The figures were produced with Pillow from the project's own CSV files; the script that draws
them is in `tools/`.

## Local preview

Open `index.html` in a browser, or serve the folder:

```bash
python -m http.server 8000
# then visit http://localhost:8000
```

## Editing

Text lives directly in the HTML — search for the heading you want to change. Regenerate the
figures after any data change:

```bash
python tools/make_figures.py
```

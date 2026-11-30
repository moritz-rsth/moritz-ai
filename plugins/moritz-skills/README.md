# Moritz's skills

Skills by Moritz Rosenthal for Claude Code and the Claude app: slides. Each skill is a `SKILL.md`
with reference files and, where useful, helper scripts; Claude loads a skill when a task matches its
description. The plugin contains no hooks, no MCP servers, no agents and no commands. Browse every
file at [moritzrosenthal.com/tools/skills](https://www.moritzrosenthal.com/tools/skills/); the source is at [https://github.com/moritz-rsth/moritz-ai](https://github.com/moritz-rsth/moritz-ai).

## Skills

- **slides**: Use when the user asks for a deck, presentation, slides, a seminar or paper talk, or a results review in the house style (bright Geist, section pills, page numbers) or invokes /slides — including talks with formulas (LaTeX/KaTeX), architecture or pipeline diagrams, and numbered sources. Always starts with a mandatory interview of the user (audience, main points, hook, slide headings) before any plan or HTML exists, and keeps on-slide text to a minimum: 1–3-word headings, no subheadings or index labels, large type.

## Install

Claude Code:

```
/plugin marketplace add moritz-rsth/moritz-ai
/plugin install moritz-skills@moritz-ai
```

Claude app (web, desktop, mobile, Cowork): Customize > Plugins > Discover, or add the marketplace
`moritz-rsth/moritz-ai` under Customize > Plugins > Add > Add marketplace.

## What runs on your machine

Nothing runs by itself. The `slides` skill ships helper scripts under `skills/slides/scripts/`
that Claude runs only when you ask for the matching step, in your working folder, with tools you
already have installed:

- `build.py` (Python): inlines SVG diagrams, media files and KaTeX formulas into one HTML file.
  Formulas use `math.mjs`, which needs the `katex` npm package installed by you (`npm i katex`).
- `diagram.py` (Python): writes SVG diagrams from a small Python description.
- `media.py` (Python): compresses photos and clips with your local `ffmpeg`.
- `extract-pptx.py` (Python): reads text out of an existing .pptx with `python-pptx`.
- `validate.js` (Node): opens the deck in a local headless Chromium through Playwright and reports
  overflow and text density.
- `export-pdf.sh` (bash): serves the deck on localhost, screenshots each slide in a headless
  Chromium and joins them into a PDF. On its first run it installs `playwright` into a temporary
  folder with `npm install` and downloads Chromium with `npx playwright install chromium`; these are
  the only network downloads any script makes.

Network: the scripts send nothing anywhere. The finished deck links the Geist fonts from Google
Fonts (`fonts.googleapis.com`), so a browser that opens it fetches that stylesheet and falls back to
system fonts offline. No analytics, no telemetry, no data about you leaves your machine.

## Third-party code and assets

The slides skill is derived from [frontend-slides](https://github.com/zarazhangrui/frontend-slides)
by Zara Zhang, MIT License, heavily modified; the original notice is kept in [LICENSE](LICENSE).
It reached this repo through the [Everything Claude Code](https://github.com/affaan-m/ECC)
collection (MIT). KaTeX (MIT) and the Geist fonts (SIL Open Font License) are not bundled: the deck
loads Geist from Google Fonts and `math.mjs` uses the `katex` package you install. The showcase
images are my own decks.

## License

MIT, see [LICENSE](LICENSE).

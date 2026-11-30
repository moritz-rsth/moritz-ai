# moritz-ai

Public [Claude Code](https://claude.com/claude-code) skills by Moritz Rosenthal. Browse them with
their files at [moritzrosenthal.com/tools/skills](https://www.moritzrosenthal.com/tools/skills/).

## Install

```
/plugin marketplace add moritz-rsth/moritz-ai
/plugin install moritz-skills@moritz-ai
```

This installs the plugin `moritz-skills`, which bundles all skills below. Update later with
`/plugin marketplace update moritz-ai`.

Other agents: copy `plugins/moritz-skills/skills/<skill>/` into the agent's skills folder.

## Skills

| Skill | What it does |
|---|---|
| [`slides`](https://www.moritzrosenthal.com/tools/skills/slides/) | Use when the user asks for a deck, presentation, slides, a seminar or paper talk, or a results review in the house style (bright Geist, section pills, page numbers) or invokes /slides — including talks with formulas (LaTeX/KaTeX), architecture or pipeline diagrams, and numbered sources. Always starts with a mandatory interview of the user (audience, main points, hook, slide headings) before any plan or HTML exists, and keeps on-slide text to a minimum: 1–3-word headings, no subheadings or index labels, large type. |

## About this repo

This repo is generated: every push to my private skills repo copies the skills I mark as public
here. Issues and pull requests are welcome, I carry changes over by hand.

## License

MIT, see [LICENSE](LICENSE).

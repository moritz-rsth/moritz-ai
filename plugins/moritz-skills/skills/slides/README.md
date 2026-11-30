# Slides

Turns a topic, a paper or your notes into a clean presentation, built as one self-contained HTML file. Bright Geist type, one accent color, very little text per slide.

Based on [frontend-slides](https://github.com/zarazhangrui/frontend-slides) by Zara Zhang, MIT License, heavily modified.

## How it works

1. **Interview first.** Claude asks about your audience, your main points, the hook and the slide headings, and builds nothing until you agree.
2. **Then a plan.** The agreed headings, the spoken line and the source of every slide go into a short plan file.
3. **Then one HTML deck.** Formulas rendered with KaTeX, SVG diagrams, numbered sources, section pills and page numbers, all in a single file that opens in any browser.
4. **Optional PDF export** for sharing or printing.

## Showcase

Three decks made with this skill.

### Autoregressive LLMs and Dense Transformer Baselines

A seminar talk on decoder-only language models, 55 slides with formulas and diagrams.

![Title slide of the Autoregressive LLMs talk](showcase/llms.jpg)

[Open the live deck](https://www.moritzrosenthal.com/presentations/generative-ai-models/autoregressive-llms.html)

### Agent Experience

A short talk on why AI agents matter and how to apply them to everyday work.

![Title slide of the Agent Experience talk](showcase/agent-experience.jpg)

[Open the live deck](https://www.moritzrosenthal.com/presentations/jour-fix/agent-experience.html)

### Controlling a Robot Arm by Prompting

A pitch for generating robot code from a plain-language prompt, with a simulated arm.

![Opening slide of the robot arm pitch](showcase/robot-arm.jpg)

[Open the live deck](https://www.moritzrosenthal.com/presentations/next-gen-programming/prompt2robocode-pitch1.html)

## Install

```
/plugin marketplace add moritz-rsth/moritz-ai
/plugin install moritz-skills@moritz-ai
```

## License

MIT

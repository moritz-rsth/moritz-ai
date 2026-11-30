# Math on slides

Read this before putting a formula on a slide. The mechanics are short; most of this file is about making a formula something the room can follow while you talk.

## Mechanics

Write LaTeX straight into the deck source, inside one of two spans:

```html
<div class="formula"><span class="tex-d">\mathrm{softmax}(z)_i = \frac{e^{z_i / T}}{\sum_j e^{z_j / T}}</span></div>
<p>temperature <span class="tex">T</span> controls how sharp it gets</p>
```

- `<span class="tex-d">` is display math: fractions, sums and matrices at full height. Put it in a `.formula` block, which sets the size (bigger than body text, since the back row has to read the indices).
- `<span class="tex">` is inline math, used inside a sentence, label, legend, table cell or stat.
- The `<head>` keeps the `<!--KATEX_CSS-->` marker from the template.
- `build.py` finds the spans and renders them with KaTeX through `scripts/math.mjs`. Formulas become plain HTML, and the KaTeX fonts are inlined, so the built deck renders offline and there's no client-side JavaScript. Run `npm i katex` once in the deck folder.
- Escape only `<`, `>` and `&` (as `&lt;`, `&gt;`, `&amp;`). Matrices need `&`, so write `\begin{bmatrix} 0 &amp; -\infty \\ 0 &amp; 0 \end{bmatrix}`. Backslashes, braces and `^`/`_` go in as-is.
- `throwOnError` is on, so a typo stops the build and prints the formula. Fix it; don't wrap it in `\text{}` to make the error go away.
- Colour one term with `\textcolor{#e0218a}{W_Q}`, which is the accent. Use it for the symbol being discussed, or for what's new compared with the previous slide.
- `\sqrt{d_k}` renders correctly. The validator ignores KaTeX's clipped √ tail, so don't swap in `\surd\overline{}`.
- Never use an image or screenshot of a formula. It doesn't scale, can't be coloured and goes blurry on the projector.

## What a formula slide looks like

The heading names the idea in 1–3 words ("Attention", "Softmax", "KV cache size"). Below it:

1. **One display formula.** Two are fine only if the second is the first one rewritten or specialised (for example, the general form, then the line with this example's numbers). More than two means split the slide.
2. **A legend of symbols**, which is optional: `.legend` with one short label per symbol (`Q looking for · K contains · V passes on`). Labels, not sentences. Leave out any symbol the speaker explains out loud anyway.
3. **The source** as a `.source-line` with a `[n]` ref if the formula comes from a paper.

```html
<div class="head"><h2>Attention</h2></div>
<div class="formula"><span class="tex-d">\mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + \textcolor{#e0218a}{M}\right)V</span></div>
<div class="legend"><span><span class="tex">Q</span> looking for</span><span><span class="tex">K</span> contains</span><span class="accent"><span class="tex">M</span> only look back</span></div>
<p class="source-line">Vaswani et al. <a class="ref" href="https://arxiv.org/abs/1706.03762" title="Vaswani et al. (2017), Attention Is All You Need">[1]</a></p>
```

## Making a formula followable

A formula on a slide gets about thirty seconds of attention. These habits make that enough:

- **Name before symbol.** Introduce the idea in plain words (the spoken line, or the previous slide's diagram), then show the formula as the precise version of what they already understood. A formula that arrives first is read as noise.
- **Use the paper's notation, and keep it consistent.** If the deck says `d` on slide 4, it doesn't say `d_model` on slide 9. Pick one and record it in the plan.
- **Use `\mathrm{}` for names**: `\mathrm{softmax}`, `\mathrm{MLP}`, `\mathrm{RMSNorm}`. Italic multi-letter names read as products of variables.
- **Plug in real numbers.** A second line with the example's actual values ("Llama 3 8B: 2 × 32 × 8 × 128 × 2 B = 128 KiB per token") is often what makes the formula land. Inline math in a `.stats` value or a `.source-line` works well for this.
- **One new piece per slide.** When a formula grows over several slides, keep the old part in ink and colour only the new term with `\textcolor`. The room sees what changed.
- **Show dimensions next to the formula, not inside it.** `W_E \in \mathbb{R}^{|V| \times d}` goes on its own line, or into the legend, rather than making the main formula longer.
- **Toy numbers stay small**: 4 dimensions, 3–5 tokens, one decimal place. A vector the room can read beats a realistic one it can't.
- **Skip derivations.** The slide shows the result; the derivation is a backup slide or a paper reference.

## Sizes and layout

- `.formula` scales with the viewport (`clamp(1.2rem, 2.6vw, 2.3rem)`), and on phones it drops to `0.9rem`. A formula that still overflows at 375 px is too long, so split it over two `tex-d` lines (`\\` inside `aligned`) or shorten it.
- Next to a diagram (`.row` with the figure at `flex: 1.6`), give the formula column `flex: 1` and use the same `.formula` class. Don't shrink it with an inline `font-size` below body size.
- Matrices: ≤ 4×4 with values, or use `\cdots` / `\vdots`. Bigger ones belong in a diagram or table.

## Checklist

- [ ] Each formula is in a `tex`/`tex-d` span and the build reports `N formulas` with no error
- [ ] At most 2 display formulas per slide, at most one coloured term per formula
- [ ] Symbols are consistent with the rest of the deck and the plan
- [ ] Source `[n]` present when the formula comes from a paper
- [ ] The validator shows no overflow at 375×667 (long formulas break there first)

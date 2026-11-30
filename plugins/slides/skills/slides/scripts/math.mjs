// Render LaTeX in a deck source with KaTeX at build time (build.py calls this when it finds formulas).
//
//   npm i katex          (once, in the deck folder or any parent)
//   node math.mjs <src.html> <out.html>
//
// <span class="tex">…</span>    inline formula
// <span class="tex-d">…</span>  display formula (fractions, sums at full size)
// <!--KATEX_CSS-->               replaced by KaTeX's stylesheet with its woff2 fonts inlined,
//                                so the built deck renders formulas offline too.
//
// Write the LaTeX as you would in a paper; only <, > and & must be escaped (&lt; &gt; &amp;).
// throwOnError is on: a typo stops the build with KaTeX's message instead of shipping red text.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const [src, out] = process.argv.slice(2);
if (!src || !out) { console.error('usage: node math.mjs <src.html> <out.html>'); process.exit(2); }

// Resolve katex from the deck's folder first, then from the working directory.
let require_, katexDir;
for (const base of [path.dirname(path.resolve(src)), process.cwd()]) {
  try {
    require_ = createRequire(path.join(base, 'x.js'));
    katexDir = path.dirname(require_.resolve('katex/package.json'));
    break;
  } catch { /* try next */ }
}
if (!katexDir) {
  console.error('katex not found: run `npm i katex` in the deck folder');
  process.exit(1);
}
const katex = require_('katex');
const decode = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');

let html = fs.readFileSync(src, 'utf8');
let n = 0;
// HTML comments, <style> and <script> pass through untouched, so they may mention the markup.
html = html.replace(/(<!--[\s\S]*?-->|<style[\s\S]*?<\/style>|<script[\s\S]*?<\/script>)|<span class="tex(-d)?">([\s\S]*?)<\/span>/g, (all, comment, d, tex) => {
  if (comment) return comment;
  n++;
  try {
    // KaTeX draws stretchy parts (√ tails) as 400em-wide SVGs clipped by their box; 100% renders the same and stays inside the slide
    return katex.renderToString(decode(tex.trim()), { displayMode: Boolean(d), throwOnError: true, output: 'html', trust: false })
      .replace(/<svg([^>]*?) width=['"]400em['"]/g, '<svg$1 width="100%"');
  } catch (e) {
    console.error(`formula ${n}: ${e.message}\n  ${tex.trim()}`);
    process.exit(1);
  }
});

const fontsDir = path.join(katexDir, 'dist', 'fonts');
let css = fs.readFileSync(path.join(katexDir, 'dist', 'katex.min.css'), 'utf8');
// keep only the woff2 source of each font, inlined as a data URI
css = css.replace(/src:url\(fonts\/([^)]+?\.woff2)\) format\("woff2"\)(,url\([^)]+\) format\("[^"]+"\))*/g, (_, file) => {
  const b64 = fs.readFileSync(path.join(fontsDir, file)).toString('base64');
  return `src:url(data:font/woff2;base64,${b64}) format("woff2")`;
});
if (n && !html.includes('<!--KATEX_CSS-->')) {
  console.error('formulas found but no <!--KATEX_CSS--> marker in <head>: add it after the Geist <link>');
  process.exit(1);
}
html = html.replace('<!--KATEX_CSS-->', n ? `<style>/* KaTeX ${katex.version}, MIT */${css}</style>` : '');
fs.writeFileSync(out, html);
console.log(`rendered ${n} formulas → ${out}`);

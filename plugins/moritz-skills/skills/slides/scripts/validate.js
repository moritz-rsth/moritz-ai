// Viewport-fit and navigation check for a built deck.
//
//   npm i playwright && npx playwright install chromium   (once)
//   node validate.js <deck.html> <screenshot-dir>
//
// For every slide at six viewport sizes it reports the element that sticks out
// furthest below the bottom bar or beyond the slide's sides, and screenshots
// the 1920x1080 / 1280x720 / 375x667 / 667x375 runs so they can be eyeballed.
// Then it drives the deck with the keyboard and a pill click and prints the
// page number and active pill after each step. Exit code 1 on any overflow.
// At 1920x1080 it also checks the text rules (font floor, SVG label size,
// heading length, subheadings/eyebrows/index labels, word budget) and prints
// them as "text" warnings.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const deck = 'file://' + path.resolve(process.argv[2]);
const shots = process.argv[3] || 'shots';
fs.mkdirSync(shots, { recursive: true });

const sizes = [[1920, 1080], [1440, 900], [1280, 720], [768, 1024], [375, 667], [667, 375]];
const screenshotAt = new Set([1920, 1280, 375, 667]);

// Text rules from SKILL.md, measured at 1920x1080 (runs in the page).
// Returns one message per broken rule; none of them fail the run on their own,
// but every one must be fixed or listed at delivery as an agreed exception.
function textCheck(i) {
  const MIN_PX = 16;      // smallest HTML text the back row can read on a projected 1080p slide
  const MIN_SVG_PX = 15;  // SVG labels, after the viewBox is scaled to the slide
  const MAX_WORDS = 15;   // visible words beyond the heading on a content slide
  const slide = document.querySelectorAll('.slide')[i];
  const out = [];
  const exempt = el => el.closest('.bar, .katex, figcaption, .ref, .source-line, .sources, .byline, .eyebrow, .tag, svg, .title-slide');
  const visible = el => { const b = el.getBoundingClientRect(); const cs = getComputedStyle(el); return b.width > 0 && b.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };

  // 1. small HTML text
  const small = new Set();
  slide.querySelectorAll('.slide-content *').forEach(el => {
    if (exempt(el) || !visible(el)) return;
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const px = parseFloat(getComputedStyle(el).fontSize);
    if (own && px < MIN_PX) small.add(`${el.tagName.toLowerCase()}.${el.className || '-'} ${px.toFixed(1)}px "${el.textContent.trim().slice(0, 24)}"`);
  });
  if (small.size) out.push(`text below ${MIN_PX}px: ${[...small].slice(0, 4).join(' | ')}`);

  // 2. small SVG labels
  const tiny = [];
  slide.querySelectorAll('svg text').forEach(t => {
    if (!visible(t)) return;
    const m = t.getScreenCTM();
    const px = parseFloat(getComputedStyle(t).fontSize) * (m ? Math.hypot(m.a, m.b) : 1);
    if (px < MIN_SVG_PX) tiny.push(`${px.toFixed(1)}px "${t.textContent.trim().slice(0, 16)}"`);
  });
  if (tiny.length) out.push(`SVG labels below ${MIN_SVG_PX}px (raise font-size or shrink the viewBox): ${tiny.slice(0, 4).join(' | ')}`);

  // 3. heading length, subheadings, eyebrows / step indices
  const head = slide.querySelector('.head');
  if (head) {
    const h2 = head.querySelector('h2');
    const words = h2 ? h2.textContent.trim().split(/\s+/).filter(x => /\w/.test(x)).length : 0;
    if (words > 3) out.push(`heading has ${words} words (max 3): "${h2.textContent.trim()}"`);
    const extra = [...head.children].filter(c => c !== h2);
    if (extra.length) out.push(`subheading/eyebrow in .head: ${extra.map(c => `<${c.tagName.toLowerCase()}> "${c.textContent.trim().slice(0, 30)}"`).join(', ')}`);
  }
  if (!slide.classList.contains('title-slide') && slide.querySelector('.slide-content .eyebrow')) out.push('eyebrow on a content slide');
  const idx = [...slide.querySelectorAll('.slide-content *')].filter(el => !exempt(el) && el.children.length === 0 && /^(step\s*\d{1,2}|0\d)[.)]?$/i.test(el.textContent.trim()) && !el.closest('table, .stat, .bars, .formula, .legend, .code, .statement'));
  if (idx.length) out.push(`index labels ("${idx.slice(0, 3).map(e => e.textContent.trim()).join('", "')}"): the order is the layout, drop the numbers`);

  // 4. word budget
  const textOf = el => {
    const c = el.cloneNode(true);
    c.querySelectorAll('.head, .katex, figcaption, .ref, .source-line, .sources, svg, table, .code, .stat .v, script, style').forEach(x => x.remove());
    return c.textContent;
  };
  if (!slide.classList.contains('title-slide') && !slide.querySelector('.sources')) {
    const words = textOf(slide.querySelector('.slide-content')).split(/\s+/).filter(x => /[A-Za-zÄÖÜäöüß]{2,}/.test(x)).length;
    const statement = slide.querySelector('.statement');
    if (statement && words > 12) out.push(`statement has ${words} words (max 12)`);
    else if (!statement && words > MAX_WORDS) out.push(`${words} visible words beyond the heading (max ${MAX_WORDS}): move them to the spoken line or split the slide`);
  }
  return out;
}

(async () => {
  const browser = await chromium.launch();
  let problems = 0;
  let warnings = 0;
  for (const [w, h] of sizes) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    await page.goto(deck);
    // Reveal everything and disable smooth scrolling so measurements are stable.
    await page.addStyleTag({ content: 'html,body{scroll-behavior:auto!important} .reveal{opacity:1!important;transform:none!important;transition:none!important}' });
    await page.waitForTimeout(300);
    const n = await page.$$eval('.slide', s => s.length);
    for (let i = 0; i < n; i++) {
      await page.evaluate(i => document.querySelectorAll('.slide')[i].scrollIntoView({ block: 'start', behavior: 'instant' }), i);
      await page.waitForTimeout(500);
      const r = await page.evaluate(i => {
        const slide = document.querySelectorAll('.slide')[i];
        const sr = slide.getBoundingClientRect();
        const barH = document.querySelector('.bar').getBoundingClientRect().height;
        const limitBottom = sr.top + sr.height - barH + 1;
        let worst = null;
        slide.querySelectorAll('.slide-content *').forEach(el => {
          const b = el.getBoundingClientRect();
          if (b.height === 0 || b.width === 0) return;
          // KaTeX draws √ and stretchy arrows as very wide SVGs that it clips itself
          if (el.closest('.katex svg')) return;
          const over = b.bottom - limitBottom;
          const overX = Math.max(b.right - (sr.left + sr.width) - 1, sr.left - b.left - 1);
          const score = Math.max(over, overX);
          if (score > 0 && (!worst || score > worst.score)) {
            worst = { score: Math.round(score), tag: el.tagName, cls: el.className, text: (el.textContent || '').trim().slice(0, 40) };
          }
        });
        return { worst, docOverflowX: document.documentElement.scrollWidth > window.innerWidth + 1, label: slide.getAttribute('aria-label') };
      }, i);
      if (r.worst || r.docOverflowX) {
        problems++;
        console.log(`${w}x${h} slide ${i + 1} (${r.label}): overflow ${JSON.stringify(r.worst)} docX=${r.docOverflowX}`);
      }
      if (w === 1920) {
        const s = await page.evaluate(textCheck, i);
        s.forEach(msg => { warnings++; console.log(`text  slide ${i + 1} (${r.label}): ${msg}`); });
      }
      if (screenshotAt.has(w)) {
        await page.screenshot({ path: `${shots}/${w}x${h}_${String(i + 1).padStart(2, '0')}.png` });
      }
    }
    await page.close();
  }

  // Keyboard navigation + pill state.
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await page.goto(deck);
  await page.waitForTimeout(400);
  const state = () => page.evaluate(() => ({
    page: document.getElementById('pageCur').textContent,
    pill: document.querySelector('.sections button.active .label').textContent,
  }));
  const seen = [];
  for (let k = 0; k < 3; k++) { await page.keyboard.press('ArrowDown'); await page.waitForTimeout(900); seen.push(await state()); }
  await page.keyboard.press('End'); await page.waitForTimeout(1200); seen.push(await state());
  await page.click('.sections li:nth-child(2) button'); await page.waitForTimeout(1200); seen.push(await state());
  console.log('nav:', JSON.stringify(seen));
  await browser.close();
  console.log(problems ? `${problems} overflow problem(s)` : 'no overflow');
  console.log(warnings ? `${warnings} text warning(s): fix them, or list each at delivery as an agreed exception` : 'text rules ok');
  process.exit(problems ? 1 : 0);
})();

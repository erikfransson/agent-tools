---
name: artefacts-style-guide
description: Use when building, refreshing or checking an artefact, a local HTML status page the user views in a browser. Triggers on "artefact", "status page", "dashboard page", "live page", and "html report for me to view".
---

# Artefacts style guide

An artefact is a self-contained local HTML page that shows the current status of a piece of work, plus the figures behind it.
Agents regenerate it whenever results change, and the user opens it in Firefox.
It is a snapshot of where things stand, so publish it early and keep it current rather than holding it back for polish.

These are defaults, derived from one long research session building live status pages for model-training results (November 2026).
Prefer them unless the user or the repo's own notes say otherwise, and a stated preference wins immediately.

## Form and place

- One file per topic at `artefacts/<topic>.html` in the repo root, with a stable name that each refresh overwrites.
- Self-contained, with CSS, scripts and data inline, no network requests, so it opens from `file://`.
- Built by one refresh command from tidy data files (csv or json), never edited by hand.
- Write the refresh command into the repo's agent instructions, with the rule that every agent that collects new results reruns it.
- Keep it local. Publish it online or copy it to Dropbox or other synced folders only when the user asks.
- Next to the page, keep only what it needs (`data/`, `scripts/`, `figs/`), and remove drafts and leftovers.

## Page order

1. Title and one sentence on what the page tracks.
2. Status line with the time of last update and counts of finished, running and pending items.
3. Where we stand, as a few bullets with the key numbers, or one to two sentences.
4. Charts.
5. A short "How to read this" with what each chart shows and how each number is evaluated.
6. Technical detail (settings, file paths), collapsed.

## Content

- Say in plain words what the data shows, at a high, qualitative level.
- State the noise bar, and call differences inside it no difference. Treat small weak signals as open, and leave a winner uncrowned when the gap is small.
- Use bold for the key messages, sparingly, so they stand out.
- Keep a table only where it adds something beyond the figures. A table that repeats a figure's data is left out.
- Use plain words for every label a reader sees. Internal run tags and code names stay in the data files, and coined terms are explained or replaced.
- Name metric, quantity, unit and set in every table header and reported number, for example "Force MAE, validation (meV/Å)". Write the metric out in place of a bare "MAE" or "error".
- Use one unit per quantity and consistent rounding across the page.

## Charts

- Dark theme by default, with a small toggle to light that is remembered in `localStorage` (wrapped in try/catch). Check contrast in dark first.
- Size charts to the window width, larger rather than smaller, with body text on the large side (about 18 px) and axis, tick and legend text to match (about 15 to 16 px).
- Give every panel its own x and y label with quantity and unit written out.
- Put training and validation (or any two sets) in separate panels with the set named in the axis label, rather than overlaying them.
- Keep the same colour and marker for the same thing in every panel and on every page.
- Use short plain legend labels.
- Hover shows exact values, and clicking a legend entry hides or shows that series.
- Reference models may be marked distinctly (for example as stars). Say on the page whether the plotted set was held out for each reference model. If it was in that model's training data, the fair comparison is our training error, and the reference may be shown in both panels with that note.
- Inline a plotting library only if the page stays one file. Hand-written SVG is fine for simple charts.

Static figures for papers and slides are a separate product made with the `figure-polish` skill, on a white background, with stable names such as `figs/<topic>-A.pdf`.
Follow `figure-polish` for the look of page charts too, where it applies.

## Skeleton

```html
<!doctype html><html data-theme="dark"><head><meta charset="utf-8">
<title>Learning curves</title>
<style>
  :root[data-theme="dark"]  { --bg:#16181d; --fg:#e6e6e6; --muted:#9aa0a6; --grid:#33363d; }
  :root[data-theme="light"] { --bg:#ffffff; --fg:#1a1a1a; --muted:#5f6368; --grid:#e0e0e0; }
  body { background:var(--bg); color:var(--fg); font:18px/1.55 system-ui,sans-serif;
         max-width:1400px; margin:0 auto; padding:16px; }
</style></head><body>
<button id="theme">Light</button>
<h1>Learning curves</h1>
<p>Force and energy errors of the models trained so far, against training-set size.</p>
<p class="status">Updated 2026-01-01 14:00. Finished 12, running 3, pending 5.</p>
<h2>Where we stand</h2><ul><li><b>Key message.</b> ...</li></ul>
<h2>Charts</h2><!-- one block per chart, inline data -->
<h2>How to read this</h2><p>...</p>
<details><summary>Technical detail</summary><!-- settings, paths --></details>
<script>
  const r = document.documentElement, b = document.getElementById('theme');
  const set = t => { r.dataset.theme = t; b.textContent = t === 'dark' ? 'Light' : 'Dark';
                     try { localStorage.setItem('theme', t); } catch (e) {} };
  try { set(localStorage.getItem('theme') || 'dark'); } catch (e) { set('dark'); }
  b.onclick = () => set(r.dataset.theme === 'dark' ? 'light' : 'dark');
</script></body></html>
```

## Ready check

Report a page as ready only once every item holds.

- [ ] The refresh command ran from the data files and the page opens from `file://` without network requests.
- [ ] Headless Firefox screenshots at two widths (about 1400 and 800 px) in dark, with profile and screenshots outside the repo, for example `firefox --headless --no-remote --profile "$P" --window-size 1400,2400 --screenshot "$P.png" file://$PWD/artefacts/<topic>.html` with `P=$(mktemp -d -p ~/snap/firefox/common)`. A snap Firefox sees neither `/tmp` nor hidden folders under home.
- [ ] Each screenshot looked at, and everything misaligned, clipped, unreadable or confusing fixed and re-rendered.
- [ ] A handful of plotted values traced back to the source data and matching.
- [ ] Every axis, header and number carries metric, quantity, unit and set, and no internal tag shows.

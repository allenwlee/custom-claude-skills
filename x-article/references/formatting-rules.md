# X Article Formatting Rules

## Platform Behavior (Preserved vs. Dropped)

- **Supported:** `# H1` (Title field), `## H2` subheadings, `**bold**`, `*italic*`, `> blockquotes`, short native bullet/numbered lists, clickable `[label](url)` links, images (`5:2` cover), and native tables (inserted via X's UI).
- **Dropped/flattened on paste:** `---` horizontal rules (omit them), inline `` `backticks` `` (use only for literal code, filenames, or flags — never plain numbers, units, or hostnames), and raw HTML `<table>` / fenced `<pre><code>` tables (flatten into proportional text).
- **Logged-out table caveat:** Native tables render properly in the logged-in X app, while X's logged-out web viewer degrades them to pipe-delimited plain text. Use a HiDPI PNG if identical logged-out rendering matters.

## Pasting into X Articles

X expects clipboard `text/html`, not raw `.md` (HTML paste preserves headings/quotes better than RTF). X does not auto-create native tables from pasted HTML, Markdown, or Sheets tables:
1. Open the CSS-free `pandoc` HTML preview in Chrome (or VS Code `Cmd+Shift+V`).
2. Paste `#` into X's separate **Title** field, then select paragraph 1 through the end (`Cmd+C` → `Cmd+V`) into the body.
3. For each table, insert a native X **Table** sized to the printed `rows × columns` (incl. header), then paste the pipe block inside it.

## Formatting Rules

### Tables
Use space-padded pipe blocks inside ` ``` ` (headers row 1, dashes row 2, no outer pipes) so they paste into X's native Table and stay legible in logged-out fallback:
```
Attempt |Model        |TTFT |tok/s
--------|-------------|-----|-----
1       |Sonnet 4.6   |2.0s | 89.2
2       |RVC (Applio) |n/a  |  n/a
```
When any model has a version number (e.g., `RVC v2`), put iterations in an `Attempt` column (`1`, `2`, `3`) instead of `v1`/`v2`. Truncate long values for narrow screens.

### Lists & Hyperlinks
- **Lists:** Use short native bulleted/numbered lists (`2–5` items) for enumerations (models tried, steps, specs); merge simple traits into prose when smoother.
- **Links:** Keep clickable `[short label](url)` links for public resources (repos, videos, podcasts, docs); strip private/internal links and bare URLs.

### File Paths & Hostnames
Drop internal paths (`/Users/`, `/tmp/`, `/home/`, `~/`, and relative script/result paths) or describe functionally. Replace model paths with model names (e.g., `Qwen3-TTS-12Hz-1.7B-Base`). Keep hostnames/ports only when relevant, capitalizing named machines consistently (`Hillary`).

### Readability, Pacing & Tone
- **Paragraphs:** Target `40–70` words (`1–3` sentences); split anything over `~100` words.
- **Subheadings:** Add a short, story-driven `##` heading every `2–4` paragraphs (`~200–300` words) — e.g., *Going Local*, *Google Colab Tips* — instead of dense lab-report titles.
- **Lead & arc:** Open with outcome, hardware/access context, and a quick transition. Each section stands alone; write for a technical reader new to the source; end with a forward-looking closer.
- **Plain English on first use:** Define acronyms, jargon, and niche tools in parentheses or one sentence on first mention while keeping exact specs.
- **Honest calibration:** Label hypotheses (*"Best guess:..."*), avoid hype (*"a step better"*), and note minimum hardware specs when featuring high-end rigs.
- **Bold sparingly:** First model mention, key terms, and critical findings only — never full sentences.
- **Blockquotes:** Max one `>` per major section for the key takeaway; never repeat it verbatim in the adjacent paragraph.

### Visuals & Pre-Publish Check
- **Visuals:** Exact **`5:2`** cover image (not `16:9`); suggest `1–2` inline visual slots (screenshot, chart, diagram).
- **Sanity check:** Balanced parentheses, no truncated list items, consistent `Attempt 1/2/3` labels, host capitalization, and language tags (`EN`/`KO`), plus all `[INSERT ... URL]` placeholders flagged.

## Example
`/Users/admin/hillary-config/docs/x-article-code-quality-2026-03-21.md` on hillary.

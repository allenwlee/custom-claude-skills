# X Article Formatting Rules

## What X Articles Support

X (Twitter) articles support a limited subset of markdown:
- `# H1` and `## H2` headers
- `**bold**`
- `> blockquotes`
- ` ```code blocks``` `
- Inline `code`
- `---` horizontal rules
- Plain paragraphs

X articles do NOT render:
- Markdown tables (`| col | col |`)
- Bullet lists (`-` or `*`)
- Numbered lists
- Hyperlinks (text renders but links are not clickable in a useful way)
- HTML tags

## Conversion Rules

### Tables → ASCII

Convert markdown tables to fixed-width ASCII. Remove `|---|---|` separator rows.
Align columns with spaces. Keep pipe separators.

Example input:
```
| Model | TTFT | tok/s |
|-------|------|-------|
| Sonnet 4.6 | 2.0s | 89.2 |
| Qwen GGUF | 633s | 2.0 |
```

Example output:
```
Model      |TTFT |tok/s
-----------|-----|-----
Sonnet 4.6 |2.0s | 89
Qwen GGUF  |633s |  2.0
```

Rules:
- Wrap in a fenced code block (` ``` `)
- Remove the `|---|` separator row
- Align each column by padding with spaces to fixed width
- Keep column headers on first row, dashes on second row
- Truncate long values if needed for readability

### Bullet Lists → Prose

Convert bullet lists to flowing sentences or short paragraphs.

Input:
```
- Fast TTFT
- Good code quality
- Missing chmod
```

Output:
```
TTFT is fast and code quality is solid, but chmod handling is missing.
```

Exception: if list items are too distinct to merge naturally, use a compact inline format:
`Item one. Item two. Item three.`

### Hyperlinks → Plain Text

Strip URLs entirely. Keep the link text only.

Input: `See the [Jellyfin issue](https://github.com/jellyfin/jellyfin/issues/10809)`
Output: `See the Jellyfin issue`

### File Paths → Strip or Summarise

Remove absolute file paths — they are internal implementation details irrelevant to a public audience. Either drop the path entirely or replace it with a short functional description.

Input: `Installed at /Users/admin/venvs/mlx/bin/vmlx-serve, running on port 1236.`
Output: `Running on port 1236.`

Input: `Script: benchmarks/kvcache/bench_kvcache.py`
Output: *(drop the line entirely — script paths add no value to a public reader)*

Input: `Raw output saved to /tmp/bench-multiway-outputs/jang-output.ts on hillary`
Output: *(drop entirely)*

Rules:
- Paths starting with `/Users/`, `/tmp/`, `/home/`, `~/' → remove or replace with functional description
- Relative paths used as internal references (script locations, result file paths) → drop
- Port numbers and hostnames (`:1236`, `hillary`) → keep if relevant to the technical point being made
- Model paths like `/Users/admin/.lmstudio/models/...` → replace with the model name only (e.g. `JANGQ-AI/Qwen3.5-397B-A17B-JANG_2L`)

### Blockquotes for Key Insights

Use `>` blockquotes to highlight the single most important takeaway per section — the thing
a reader should remember if they skim. Don't blockquote everything; one per major section max.

### Bold: Sparingly

Use `**bold**` for model names on first mention, key terms, and critical findings only.
Do not bold entire sentences.

### Headers

Keep `#` and `##` headers. They render in X articles and provide structure.

### Code Blocks

Keep all code blocks. They render correctly in X articles.

### Tone and Structure

- Lead with what changed or what's interesting — not with background
- Each section should stand alone; readers may jump in anywhere
- End with a forward-looking closer ("What's Next", "Next up:", etc.)
- Write for someone technical who hasn't read the source document
- Prefer short paragraphs (2-4 sentences) over long ones

## Example

See `/Users/admin/hillary-config/docs/x-article-code-quality-2026-03-21.md` on hillary for
a full worked example converting a benchmark results `.md` into X article format.

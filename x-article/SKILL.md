---
name: x-article
description: Reformats a markdown file into a readable, copy-paste-ready X Article with HTML preview delivery. Use when the user invokes /x-article with a file path, or asks to format/convert a .md file for X or Twitter.
---

# X Article Formatter

Reformats a markdown file into an X Article, renders clean HTML for rich-text pasting, and opens it for review.

## Workflow

1. **Read source.** `Read` local paths; for `hillary:` paths strip the prefix and run `ssh hillary "cat /path/to/file.md"`.
2. **Load `references/formatting-rules.md`** and apply every platform, pacing, and editorial rule.
3. **Convert.**
   - Preserve all metrics, model names, and technical values verbatim. Label speculation explicitly (*"Best guess:..."*).
   - Web-search before claiming an external tool, trainer, or feature does not exist.
   - Flag missing public URLs with `[INSERT ... URL]`.
4. **Write `<original>-x.md`** in the same directory (`Write` locally, or `ssh hillary "cat > /path/to/file-x.md" << 'EOF'`).
5. **Render & deliver HTML.** X parses clipboard `text/html`, not raw Markdown. Render without custom CSS and deliver via `show-locally`:
   ```bash
   pandoc -s -f gfm -t html "<output-md>" -o "/tmp/<basename>.html"
   python3 ~/.agents/skills/show-locally/scripts/show_on_local.py show "/tmp/<basename>.html"
   ```
   - Pass `--no-open` on every follow-up revision in the same session to overwrite in place for `Cmd+R`.
   - Fallbacks: local `open` (on the user's Mac), VS Code Markdown Preview (`Cmd+Shift+V`), or `pandoc -f gfm -t html "<output-md>" | textutil -stdin -format html -convert rtf -stdout | pbcopy`.
6. **Confirm.** Print `.md` and `.html` paths, any `[INSERT ... URL]` placeholders, exact `rows × columns` (incl. header) per table, and `1–2` suggested inline visual slots (noting `5:2` cover). Remind the user to paste `#` into the Title field, paste the body from paragraph 1, and insert a native X **Table** of the listed size before pasting each pipe block.

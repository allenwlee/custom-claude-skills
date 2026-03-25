---
name: x-article
description: Reformats any markdown file into X (Twitter) article format. Converts markdown tables to ASCII, bullet lists to prose, strips hyperlinks, and applies X article conventions. Use when the user invokes /x-article with a file path, or asks to format/convert a .md file for X or Twitter.
---

# X Article Formatter

Reformats a markdown file into a copy-paste-ready X article. X articles support a limited markdown subset — tables and bullet lists require conversion.

## Workflow

### 1. Read the source file

For local paths — use the Read tool directly.

For `hillary:` prefixed paths — strip the prefix, read via SSH:
```bash
ssh hillary "cat /path/to/file.md"
```

### 2. Load the formatting rules

Read `references/formatting-rules.md` before converting. It contains the full rules with examples.

### 3. Convert the content

Apply all formatting rules from the reference file. Key transforms:

- **Tables** → ASCII fixed-width inside a fenced code block
- **Bullet lists** → prose paragraphs
- **Hyperlinks** → plain text, URLs dropped
- **File paths** → strip or replace with functional description (public audience, paths are irrelevant)
- **Blockquotes** → one `>` per major section for the key insight
- **Headers, code blocks, bold, horizontal rules** → keep as-is
- **Tone** → short paragraphs, end with a forward-looking closer

Preserve all metrics, model names, and technical values exactly — do not paraphrase numbers.

### 4. Write the output

Output path: same directory as source, filename `<original>-x.md`.

For local files — use the Write tool.

For hillary files — write back via SSH:
```bash
ssh hillary "cat > /path/to/file-x.md" << 'EOF'
<content>
EOF
```

### 5. Confirm

Print the full output path when done.

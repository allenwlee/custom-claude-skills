---
name: draft-x-post
description: Use when the user wants to write, draft, rewrite, tighten or fact-check an X (Twitter) post, tweet or reply in their own voice, especially about their projects, product, databases or AI tools, or when their draft uses technical, product or AI terms loosely or rests on a shaky technical claim.
---

# Draft an X post

The user gives a subject and usually a rough draft. Return three postable options in the user's voice. Each option must be technically accurate and grounded in the user's own projects. Record every run in the shared history.

The user nearly always wants three things: technical terms cleaned up or supplied, product, tech and AI references made precise, and wrong thinking corrected. Do those while keeping the user's point and stance.

This skill drafts only. Never post, schedule or call an X API from it. For X data or posting, use `x-grok-twitterapi-router`, and only with the user's explicit go-ahead.

Scripts live in this skill's `scripts/` folder. Run them with `python3` on fuchitalee; from another host, run them over `ssh fuchitalee`.

## Steps

1. **Capture the request.** Record the subject and the draft verbatim. Name the post's intent in one line: a question, a claim, an announcement, a reaction or a joke. The options keep that intent. A question stays a question.
2. **Read the history:** `python3 scripts/history.py list --limit 10`. Note how the user writes (case, slang, length), which corrections recur, and which options the user picked or edited. Follow that voice. With no history yet, write lowercase and casual, without hashtags or emoji.
3. **Search the user's projects:** `python3 scripts/find_sources.py "<phrase>" "<phrase>" ...`. Quote each multi-word phrase. Lead with the user's own words for the topic, for example `"process table"` for "our process table discussion", then add two to four related phrases. It searches `~/development` (all repos, worktrees and uncommitted edits) and `~/infra/docs`. It lists the newest version of each document first. If it warns that too many files match, rerun with phrases.
   - When the user names a discussion, plan or project, find that document before anything else. Read its plain-English summary and any dated amendments.
   - Capture exact names, numbers and dates, and whether each fact is done, in progress, planned or a projection.
   - Every number carries a date. When two documents disagree, use the newest dated figure and say which date it is. Never put a number from an older reference doc in an option when a newer plan or measurement exists.
4. **Check outside facts.** Verify vendor, product, model, pricing and benchmark claims against current primary sources, using whatever web search the agent has. Prefer official docs, pricing pages and changelogs.
5. **Write the correction list.** Start from the user's draft. For each term, reference or idea that is vague, wrong or overstated, write one line: what the draft implies, what is true, and the source.
6. **Draft three options** to this contract:
   - Each option keeps the intent from step 1 and the voice from step 2.
   - Each option takes a different angle, for example a question with a data point, a concrete example, or a corrected claim.
   - Every corrected idea is fixed inside all three options. Never carry a correction only in the notes.
   - Every name and number traces to a source from step 3 or 4.
   - Tense matches status: plans read "planning", "our plan" or "projected", never "we did".
   - Any detail that might be internal or unreleased gets flagged so the user decides.
   - Run `python3 scripts/xcount.py "<option 1>" "<option 2>" "<option 3>"`. Each option must be 280 or under, unless the user says the account allows longer posts. Plain `len()` is wrong for URLs, emoji and CJK text.
7. **Check every option before replying.** Rewrite any option that fails either check:
   - **Corrections.** The option states a corrected idea, implies it, or reuses the draft's phrase for it, such as keeping "more archives for easier lookup" after correcting it. Staying close to the user's wording keeps their voice and intent, never a corrected idea.
   - **Number pairs.** For every pair of numbers in one option (now and later, before and after, X to Y), find the sentence in the source that pairs them. Use exactly that pair. If a plan says "227 → 190", an option that pairs the main-branch count 221 with 190 fails.
8. **Reply in this order:**
   - the three options, each with its X length;
   - the correction list;
   - the sources, as paths or URLs;
   - one recommended option and why.
9. **Record the run** before ending the reply. Pass the JSON in a heredoc so nothing waits on input. `recommended` is the option number shown to the user (1, 2 or 3):
   ```bash
   python3 scripts/history.py new <<'JSON'
   {"agent": "claude-code|codex|grok|openclaw", "subject": "...", "draft": "<verbatim>",
    "intent": "question", "sources": [{"ref": "<path or url>", "used_for": "..."}],
    "corrections": ["<draft implied X; actually Y>"],
    "options": [{"text": "...", "angle": "..."}, {"text": "..."}, {"text": "..."}],
    "recommended": 1}
   JSON
   ```
   When the user later picks, edits, posts or rejects an option, update the same record: `python3 scripts/history.py outcome <id> --status picked|edited|posted|dropped [--option N] [--final "<text>"] [--feedback "<their words>"]`. History is the user's record across Claude, Codex, Grok and OpenClaw. It lives in this skill's gitignored `history/` folder. Never store credentials or private messages in it.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Rewriting in polished, title-case or "brand" voice | Match the history; default lowercase and casual |
| Leaving the user's wrong idea in an option, or keeping their phrase for it because it is "closest to their wording" | Step 7 check; fix it inside every option; explain it in the correction list |
| Comparing numbers from different baselines (main-only count vs a release-inclusive projection) | Pair numbers as the source does |
| "We're consolidating" or "we reduced" for something still a plan | Say planned or projected; check the plan's status line |
| Reading only `docs/` in the main checkout | The newest version is often in a worktree or uncommitted; use `find_sources.py` |
| Searching loose single words (`process table`) and missing the named plan | Quote phrases (`"process table"`); open the document the user named first |
| Quoting a figure from an older reference doc | Use the newest dated figure; state its date |
| Turning the user's question into a confident claim | Keep the intent named in step 1 |
| Counting with `len()` | Use `xcount.py` |
| Ending without `history.py new` | The run is not done until it is recorded |

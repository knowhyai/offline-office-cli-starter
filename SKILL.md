---
name: offline-office-cli-starter
description: Use for local Markdown-to-HTML decks, CSV quote audits, duplicate checks, and formula-neutralized CSV copies.
---

# offline-office-cli-starter

- Run `python3 scripts/md_to_deck.py INPUT.md -o OUTPUT.html`. Use one `# Title` per slide, optional `- bullets`, and `---` between slides.
- Run `python3 scripts/csv_audit.py INPUT.csv --header` for a CSV with a header. Add `--safe-output COPY.csv` when asked for a formula-neutralized copy.
- Treat audit exit 1 as findings and exit 2 as an input or output error. Report record and column numbers from the audit.
- Run from the repository root with Python 3.9 or later.

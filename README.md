# Offline Office CLI Starter

Turn Markdown outlines into offline HTML slides and catch malformed CSV, duplicate records, and spreadsheet formula risks from your terminal.

![Outline-to-presentation preview in the Offline Office Power Kit](assets/preview.png)

The screenshot shows the companion Pro Kit. This starter runs locally with Python 3.9 or later and uses only the standard library.

## Quick start

Run these commands from the cloned repository.

```sh
python3 scripts/md_to_deck.py samples/launch.md -o launch.html
python3 scripts/csv_audit.py samples/tasks.csv --header --safe-output tasks-safe.csv
python3 -m unittest discover -s tests -v
```

Open `launch.html` in a browser. The sample CSV intentionally produces findings and exits with status 1.

```text
Wrote 2 slides to launch.html
Duplicate record 3 (first seen at record 2)
Formula risk at record 4, column 2
4 records | 1 duplicates | 1 formula risks
Wrote neutralized CSV to tasks-safe.csv
```

## Commands

- `md_to_deck.py OUTLINE -o HTML` renders one editorial theme at 16:9. Start each slide with `# Title`, add optional `- bullet` lines, and put `---` between slides. Titles and bullets render as literal text.
- `csv_audit.py INPUT [--header] [--safe-output CSV]` reads UTF-8 comma-separated records with RFC 4180 quoting and CRLF or LF endings. `--header` excludes the first record from duplicate detection. `--safe-output` quotes every field and prefixes flagged formula cells with an apostrophe. Audit positions use one-based record and column numbers, including the header.
- Each command supports `--help`. Exit 0 means success. CSV audit uses exit 1 for findings. Exit 2 means invalid input or an I/O error.

## Feature comparison

| Feature | Free MIT Starter | Full Offline Pro Studio |
| --- | --- | --- |
| Presentations | Standalone 16:9 HTML in one editorial theme | Editable PowerPoint export with speaker notes and three themes |
| Spreadsheets | Strict CSV audit and a formula-neutralized copy | Formula-driven XLSX merger |
| Writing and charts | Markdown slide outline | Executive summarizer and publication SVG and PNG charts |
| Workflow | Two local commands | Multi-tab offline studio and four AI skills |

[Free interactive browser demo](https://knowhy.itch.io/offline-office-power-kit) · [$12 Pro Kit on Gumroad](https://orientai.gumroad.com/l/offline-office-power-kit) · [Pro Kit on Ko-fi](https://ko-fi.com/s/f243096410) · [$39 8-in-1 Complete Bundle](https://orientai.gumroad.com/l/knowhy-complete-bundle)

## License

[MIT](LICENSE)

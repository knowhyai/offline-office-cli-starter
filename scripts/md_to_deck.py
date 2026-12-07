#!/usr/bin/env python3
"""Convert a Markdown slide outline to a standalone HTML deck."""

import argparse
import html
import sys
from pathlib import Path


def parse_outline(text):
    slides = []
    title = None
    bullets = []
    for line_number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line == "---" and title is not None:
            slides.append((title, bullets))
            title, bullets = None, []
        elif line.startswith("# ") and title is None:
            title = line[2:].strip()
        elif line.startswith("- ") and title is not None:
            bullets.append(line[2:].strip())
        else:
            expected = "a title (# ...)" if title is None else "a bullet (- ...) or separator (---)"
            raise ValueError(f"line {line_number}: expected {expected}")
    if title is None:
        raise ValueError("expected a title at the end of the outline")
    slides.append((title, bullets))
    return slides


def render_deck(slides):
    sections = []
    for number, (title, bullets) in enumerate(slides, 1):
        items = "\n".join(f"<li>{html.escape(bullet)}</li>" for bullet in bullets)
        content = f"<ul>\n{items}\n</ul>" if items else ""
        sections.append(
            f'<section class="slide" aria-labelledby="slide-{number}">'
            f'<h1 id="slide-{number}">{html.escape(title)}</h1>{content}</section>'
        )
    body = "\n".join(sections)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(slides[0][0])}</title>
<style>
html {{ color: #2d2b27; background: #e6e2d8; }}
body {{ margin: 0 auto; max-width: 72rem; padding: 3vw; font: 1rem/1.45 system-ui, sans-serif; }}
.slide {{ box-sizing: border-box; width: 100%; aspect-ratio: 16 / 9; overflow: auto;
  padding: 6% 8%; background: #fcfaf3; border-top: .35rem solid #a74632;
  margin: 0 0 2rem; overflow-wrap: anywhere; }}
h1 {{ font: 700 clamp(1.4rem, 5vw, 4.5rem)/1.08 Georgia, serif; margin: 0 0 .65em; }}
li {{ font-size: clamp(.9rem, 2.4vw, 2rem); margin: .3em 0; }}
@media print {{
  @page {{ size: 16in 9in; margin: 0; }}
  body {{ max-width: none; padding: 0; }}
  .slide {{ margin: 0; break-inside: avoid; print-color-adjust: exact; }}
  .slide + .slide {{ break-before: page; }}
}}
</style>
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outline", type=Path, help="UTF-8 Markdown outline")
    parser.add_argument("-o", "--output", required=True, type=Path, help="output HTML file")
    args = parser.parse_args()
    try:
        if args.output.resolve() == args.outline.resolve() or (
            args.output.exists() and args.output.samefile(args.outline)
        ):
            raise ValueError("the output must differ from the input")
        slides = parse_outline(args.outline.read_text(encoding="utf-8-sig"))
        args.output.write_text(render_deck(slides), encoding="utf-8")
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(f"Wrote {len(slides)} slides to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

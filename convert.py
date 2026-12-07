"""Render a Markdown resume as a searchable, single-column PDF."""

import argparse
from html import escape
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from markdown_it import MarkdownIt
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate


BODY = ParagraphStyle("Body", fontName="Helvetica", fontSize=10.5, leading=15,
                      spaceAfter=5, textColor=HexColor("#222222"))
NAME = ParagraphStyle("Name", parent=BODY, fontName="Helvetica-Bold", fontSize=27,
                      leading=32, alignment=TA_CENTER, spaceAfter=5, keepWithNext=True)
CONTACT = ParagraphStyle("Contact", parent=BODY, fontSize=10, alignment=TA_CENTER,
                         spaceAfter=9, keepWithNext=True)
SECTION = ParagraphStyle("Section", parent=BODY, fontName="Helvetica-Bold", fontSize=13,
                         leading=17, spaceBefore=11, spaceAfter=5, keepWithNext=True)
ROLE = ParagraphStyle("Role", parent=BODY, fontName="Helvetica-Bold", fontSize=11,
                      spaceBefore=5, spaceAfter=2, keepWithNext=True)
DATE = ParagraphStyle("Date", parent=BODY, fontSize=10, keepWithNext=True)
BULLET = ParagraphStyle("Bullet", parent=BODY, leftIndent=13, bulletIndent=1)

INLINE_TAGS = {
    "strong_open": "<b>", "strong_close": "</b>",
    "em_open": "<i>", "em_close": "</i>",
    "link_close": "</a>", "hardbreak": "<br/>", "softbreak": " ",
}


def inline_markup(tokens):
    parts = []
    for token in tokens:
        if token.type == "text":
            parts.append(escape(token.content, quote=False))
        elif token.type == "code_inline":
            parts.append(f'<font face="Courier">{escape(token.content)}</font>')
        elif token.type == "link_open":
            url = token.attrGet("href") or ""
            if urlsplit(url).scheme not in {"https", "http", "mailto"}:
                raise ValueError("links must use https://, http://, or mailto:")
            parts.append(f'<a href="{escape(url)}" color="#234E75">')
        elif token.type in INLINE_TAGS:
            parts.append(INLINE_TAGS[token.type])
        else:
            raise ValueError(f"unsupported inline Markdown: {token.type}")
    return "".join(parts)


def render(markdown):
    tokens = MarkdownIt("commonmark", {"html": False}).parse(markdown)
    if not tokens or tokens[0].type != "heading_open" or tokens[0].tag != "h1":
        raise ValueError("start with a level-one heading containing the candidate's name")

    title = tokens[1].content
    if not title.strip():
        raise ValueError("the candidate's name cannot be empty")

    story = []
    in_list = False
    block = None
    for token in tokens:
        match token.type:
            case "bullet_list_open":
                if in_list:
                    raise ValueError("use flat bullet lists")
                in_list = True
            case "bullet_list_close":
                in_list = False
            case "heading_open" | "paragraph_open":
                block = token.tag
            case "inline":
                if block == "h1" and not story:
                    style = NAME
                elif block == "h2" and not in_list:
                    style = SECTION
                elif block == "h3" and not in_list:
                    style = ROLE
                elif block == "p":
                    if in_list:
                        style = BULLET
                    elif len(story) == 1:
                        style = CONTACT
                    elif story[-1].style is ROLE and token.content.startswith("*"):
                        style = DATE
                    else:
                        style = BODY
                else:
                    raise ValueError("use one # name, ## sections, and ### role headings outside lists")
                story.append(Paragraph(inline_markup(token.children or []), style,
                                       bulletText="•" if style is BULLET else None))
            case "heading_close" | "paragraph_close" | "list_item_open" | "list_item_close":
                pass
            case _:
                raise ValueError(f"unsupported block Markdown: {token.type}")

    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=letter, title=title, invariant=True,
                                 leftMargin=50, rightMargin=50, topMargin=48, bottomMargin=48)
    document.build(story)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=Path("resume.md"))
    parser.add_argument("output", nargs="?", type=Path, default=Path("resume.pdf"))
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("source and output must be different files")
    try:
        pdf = render(args.source.read_text(encoding="utf-8"))
        args.output.write_bytes(pdf)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()

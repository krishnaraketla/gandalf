from html import escape
from typing import Annotated

from markdown_it import MarkdownIt
from playwright.async_api import async_playwright

from .. import Kit, rune
from ..files import fresh, made
from . import inline

STYLE = """
@page { margin: 22mm 18mm; }
body { font: 11pt/1.55 -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1d1b18; }
h1 { font-size: 22pt; margin: 0 0 6mm; } h2 { font-size: 15pt; margin-top: 8mm; } h3 { font-size: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 4mm 0; } th, td { border: 1px solid #cfcac3; padding: 4px 8px; text-align: left; }
th { background: #f1eee9; } code { background: #f1eee9; padding: 1px 4px; border-radius: 3px; font-size: 10pt; }
pre { background: #f1eee9; padding: 8px 10px; border-radius: 4px; white-space: pre-wrap; } img { max-width: 100%; }
blockquote { border-left: 3px solid #cfcac3; margin-left: 0; padding-left: 10px; color: #55504a; }
"""


@rune("write")
async def pdf(kit: Kit, title: Annotated[str, "the document's title, shown at the top"],
              text: Annotated[str, "the document in Markdown: headings, paragraphs, lists, tables, and pictures from your workspace as ![what](images/x.png)"],
              path: Annotated[str, "where to keep it in your workspace, such as reports/march.pdf; empty for a new name"]) -> str:
    """Make a PDF from Markdown: a report, a letter, a summary, an invoice. Kept in your workspace and shown in the chat."""
    where = fresh(kit, path, "documents", ".pdf")
    body = MarkdownIt("commonmark", {"html": False}).enable("table").render(text)  # what is written is never run as HTML
    page = f"<!doctype html><meta charset=utf-8><title>{escape(title)}</title><style>{STYLE}</style>" \
           f"{f'<h1>{escape(title)}</h1>' if title else ''}{inline(kit, body)}"
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(java_script_enabled=False)
            await context.route("**/*", lambda route: route.abort())  # nothing is fetched: the page holds all it shows
            sheet = await context.new_page()
            await sheet.set_content(page, wait_until="load")
            await sheet.pdf(path=where, format="A4", print_background=True)
        finally:
            await browser.close()
    return f"Made the PDF {made(kit, where)}"

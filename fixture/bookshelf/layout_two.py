"""Layout two: the same site after a redesign. Tables, new ids and classes, new labels, no test ids."""

from html import escape

from .books import SHELVES


def shell(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Bookshelf | {escape(title)}</title></head>
<body>
<header><a href="/">Start</a> | <a href="/shelf">Shelves</a> | <a href="/sign-out">Log out</a></header>
<form action="/search" method="get" id="finder-form">
  <input type="text" name="q" id="finder" placeholder="Find a book">
  <button type="submit">Go</button>
</form>
<section id="content">{body}</section>
</body></html>"""


def options(values):
    return "".join(f"<option>{value}</option>" for value in values)


def home(books):
    links = "".join(f'<div class="pick"><a href="/book/{b["id"]}">{escape(b["title"])}</a></div>' for b in books)
    return shell("Start", f"<h2>Our picks</h2>{links}")


def results(query, books):
    rows = "".join(
        f'<tr class="hit"><td><a class="book-link" href="/book/{b["id"]}">{escape(b["title"])}</a></td>'
        f'<td class="by">{escape(b["author"])}</td></tr>'
        for b in books
    )
    found = f'<table id="hits">{rows}</table>' if books else '<div class="empty">Nothing matched</div>'
    return shell("Find", f"<h2>Matches for {escape(query)}</h2>{found}")


def book(book, shelf, stars):
    return shell(book["title"], f"""
<h2 class="book-name">{escape(book["title"])}</h2>
<div class="by">{escape(book["author"])}</div>
<div class="score">{book["rating"]} / 5</div>
<div class="blurb">{escape(book["about"])}</div>
<div class="mine">Shelf: {shelf or "none"}</div>
<div class="my-stars">Stars: {stars or "none"}</div>
<form action="/book/{book["id"]}/shelf" method="post">
  <select name="shelf" id="shelf-picker">{options(SHELVES)}</select> <button>Shelve</button>
</form>
<form action="/book/{book["id"]}/rate" method="post">
  <select name="stars" id="star-picker">{options(range(1, 6))}</select> <button>Save rating</button>
</form>
<form action="/book/{book["id"]}/delete" method="post"><button>Remove book</button></form>""")


def shelf(shelved):
    rows = "".join(
        f'<tr class="kept"><td><a class="book-link" href="/book/{b["id"]}">{escape(b["title"])}</a></td>'
        f'<td class="where">{name}</td></tr>'
        for b, name in shelved
    )
    return shell("Shelves", f'<h2>Shelves</h2><table id="kept">{rows}</table>')

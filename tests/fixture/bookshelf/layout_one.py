"""Layout one: lists, test ids and labelled controls."""

from html import escape

from .books import SHELVES


def shell(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{escape(title)} · Bookshelf</title></head>
<body>
<nav><a href="/">Home</a> <a href="/shelf">My shelf</a> <a href="/sign-out">Sign out</a></nav>
<form action="/search" method="get" role="search">
  <input type="search" name="q" aria-label="Search books" data-testid="search-box">
  <button type="submit">Search</button>
</form>
<main>{body}</main>
</body></html>"""


def options(values):
    return "".join(f"<option>{value}</option>" for value in values)


def home(books):
    links = "".join(f'<li><a href="/book/{b["id"]}">{escape(b["title"])}</a></li>' for b in books)
    return shell("Home", f"<h1>Bookshelf</h1><ul>{links}</ul>")


def results(query, books):
    rows = "".join(
        f'<li class="result" data-testid="result"><a class="title" href="/book/{b["id"]}">{escape(b["title"])}</a> '
        f'<span class="author">{escape(b["author"])}</span></li>'
        for b in books
    )
    found = f'<ul data-testid="results">{rows}</ul>' if books else '<p data-testid="no-results">No books found</p>'
    return shell("Search", f"<h1>Results for {escape(query)}</h1>{found}")


def book(book, shelf, stars):
    return shell(book["title"], f"""
<h1 data-testid="book-title">{escape(book["title"])}</h1>
<p class="author">{escape(book["author"])}</p>
<p>Average rating <span data-testid="rating">{book["rating"]}</span></p>
<p class="about">{escape(book["about"])}</p>
<p data-testid="my-shelf">{f"On your shelf: {shelf}" if shelf else "Not on a shelf"}</p>
<p data-testid="my-rating">{f"Your rating: {stars}" if stars else "Not rated"}</p>
<form action="/book/{book["id"]}/shelf" method="post">
  <select name="shelf" aria-label="Shelf">{options(SHELVES)}</select> <button>Add to shelf</button>
</form>
<form action="/book/{book["id"]}/rate" method="post">
  <select name="stars" aria-label="Your rating">{options(range(1, 6))}</select> <button>Rate</button>
</form>
<form action="/book/{book["id"]}/delete" method="post"><button>Delete book</button></form>""")


def shelf(shelved):
    rows = "".join(
        f'<li data-testid="shelved"><a class="title" href="/book/{b["id"]}">{escape(b["title"])}</a> '
        f'<span class="shelf-name">{name}</span></li>'
        for b, name in shelved
    )
    return shell("My shelf", f"<h1>My shelf</h1><ul>{rows}</ul>")

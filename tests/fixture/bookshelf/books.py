"""The catalogue."""

SHELVES = ["to-read", "reading", "read"]

BOOKS = [
    {"id": 1, "title": "Dune", "author": "Frank Herbert", "rating": 4.3,
     "about": "A desert planet, a great house, and the spice everyone wants."},
    {"id": 2, "title": "The Left Hand of Darkness", "author": "Ursula K. Le Guin", "rating": 4.1,
     "about": "An envoy visits a world whose people have no fixed gender."},
    {"id": 3, "title": "A Wizard of Earthsea", "author": "Ursula K. Le Guin", "rating": 4.0,
     "about": "A young wizard looses a shadow and must hunt it down."},
    {"id": 4, "title": "The Hobbit", "author": "J. R. R. Tolkien", "rating": 4.3,
     "about": "A reluctant burglar goes there and back again."},
    {"id": 5, "title": "Neuromancer", "author": "William Gibson", "rating": 3.9,
     "about": "A washed-up hacker takes one last job."},
    {"id": 6, "title": "Kindred", "author": "Octavia E. Butler", "rating": 4.3,
     "about": "A writer is pulled back in time to a Maryland plantation."},
]

BY_ID = {book["id"]: book for book in BOOKS}

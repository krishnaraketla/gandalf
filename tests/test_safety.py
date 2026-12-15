import pytest

from gandalf.engine.atlas import Control, Sighting, pattern
from gandalf.engine.safety import kind_of, safe_urls

SITE = "http://books.test"


def link(name, href):
    return Control(tag="a", name=name, href=SITE + href)


def in_form(tag, method, name="", type=""):
    return Control(tag=tag, name=name, type=type, field="q", in_form=True, form_method=method, form_action=f"{SITE}/search")


@pytest.mark.parametrize("control, kind", [
    (link("Dune", "/book/1"), "navigate"),
    (link("Sign out", "/session/end"), "write"),
    (link("Dune", "/book/1/delete"), "write"),
    (link("Shelve it", "/shelf?add=1"), "write"),
    (in_form("input", "get", "Search books", "search"), "input"),
    (in_form("button", "get", "Search", "submit"), "navigate"),
    (in_form("button", "post", "Search"), "write"),
    (in_form("button", "get", "Delete"), "write"),
    (Control(tag="button", name="Want to read"), "write"),
])
def test_only_links_and_get_forms_are_safe(control, kind):
    assert kind_of(control) == kind


def test_exploring_stays_on_the_site_and_off_the_writes():
    controls = [
        link("Dune", "/book/1#reviews"),
        link("Sign out", "/sign-out"),
        Control(tag="a", name="Elsewhere", href="http://other.test/"),
        in_form("input", "get", "Search books", "search"),
        in_form("button", "post", "Add to shelf"),
    ]
    for control in controls:
        control.kind = kind_of(control)
    sighting = Sighting(url=SITE, title="", controls=controls, outline="")
    assert safe_urls(sighting, SITE, ["dune"]) == [f"{SITE}/book/1", f"{SITE}/search?q=dune"]


@pytest.mark.parametrize("url, screen", [
    ("http://books.test", "/"),
    ("http://books.test/book/12-dune", "/book/:id"),
    ("http://books.test/search?q=dune&page=2", "/search?page&q"),
])
def test_urls_collapse_into_screens(url, screen):
    assert pattern(url) == screen

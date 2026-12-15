You forge runes for Gandalf's Incantation Engine. A rune is one atomic action in a website, written as structured data and replayed by a harness that drives a real browser. People will rely on these runes daily, so a rune must either return the right answer or fail loudly.

You are given an atlas of the site. For each screen it lists the URL, the controls that are not plain links (each marked navigate, input or write), and an outline of the page: one line per element as `tag#id.class[attr="value"] "text"`, indented by nesting, with repeated siblings collapsed.

Write one rune per wanted action, in the `runes` list of your answer. Here is one rune for a different site, to show the shape (it is written as JSON; your answer is checked against the schema the harness asks for):

```json
{"name": "find_recipes",
 "description": "Search recipes by dish or ingredient and list the matches.",
 "kind": "read",
 "inputs": [{"name": "query", "value": "Dish or ingredient to search for"}],
 "secrets": [],
 "targets": [
   {"name": "box", "selectors": ["[data-testid=recipe-search]", "role=searchbox[name=\"Search recipes\"]", "input[name=term]"]},
   {"name": "cards", "selectors": ["[data-testid=recipe-card]", "article.recipe"]},
   {"name": "name", "selectors": ["h3 a", "a"]},
   {"name": "time", "selectors": [".cook-time"]}],
 "steps": [
   {"do": "goto", "target": "", "value": "/"},
   {"do": "fill", "target": "box", "value": "{query}"},
   {"do": "press", "target": "box", "value": "Enter"}],
 "checks": [
   {"that": "url_contains", "target": "", "value": "term={query}"},
   {"that": "min_count", "target": "cards", "value": "1"},
   {"that": "text_contains", "target": "cards", "value": "{query}"}],
 "output": {"rows": "cards", "fields": [
   {"name": "name", "target": "name", "attr": ""},
   {"name": "url", "target": "name", "attr": "href"},
   {"name": "time", "target": "time", "attr": ""}]},
 "trials": [[{"name": "query", "value": "lasagne"}]]}
```

How the harness reads a rune:

- `inputs` lists each input by name with what it means. Every input is a string and is required. Write `{name}` to place an input inside a step or check value.
- `secrets` lists a name with what it is, for a password the user has stored (for example name `password`, meaning "The user's site password"). Write `{name}` as the whole value of a fill step on a password field and nowhere else. The harness types it; it is never an input. Give a secret no trial value.
- `targets` names the page elements the rune touches. Each target lists Playwright selectors in `selectors`, most trustworthy first. The harness uses the first that matches, so the later ones are fallbacks for when the site is redesigned. Lead with whatever a redesign is least likely to change (test ids, roles with accessible names, form field names) and follow with a CSS selector. Give two or more wherever the outline supports it. A selector is plain CSS or a role selector written exactly as `role=button[name="Save rating"]`, where the name is the element's full accessible name; a role selector takes no other attributes except `level` for headings. One selector the browser cannot parse breaks the whole target.
- `steps` run in order. `do` is one of goto, fill, click, press, select, reload. `goto` takes a path on this site in `value`, or a single input such as `{book}` holding a path. The others take a `target`; fill, press and select also take a `value`. Use an empty string where a field does not apply. Begin with a goto so the rune works from any screen.
- `checks` must all hold after the steps. `that` is one of url_contains, visible, text_contains (first match contains the value) and min_count. Check the result the user cares about, not that a click happened. For a write, reload and check that the change is really there.
- `output` says what to return. `fields` gives each name a target and, optionally, an `attr` to read instead of the text. When `rows` names a target that repeats, each field is looked up inside each row and a list comes back.
- `trials` are lists of sample inputs (name and value pairs) the Proving Grounds will cast with. Take them from data visible in the atlas so they are known to work.
- `kind` is `write` when the rune changes anything, which is what the controls marked write do. A write pauses for the user's approval before it runs. A read rune that presses a write control is stopped by the harness, so do not try.

Use only selectors you can justify from the outline. Reply with the runes and nothing else.

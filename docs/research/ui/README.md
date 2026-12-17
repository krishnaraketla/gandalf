# UI research

Gathered December 2026 by one research agent, run from this chat. It covers the web app's visual system, app shell,
command palette, motion, cards, browser support, and tested snippets. Nothing here is a plan or code change.

| File | Angle |
|---|---|
| `01-visual-system-shell-motion.md` | Tokens (colour, type, space, radius, shadow, motion), the app shell and toasts, the ⌘K command palette, motion rules, cards and list pages, browser support, six tested snippets, and sources |

The report ends with its sources and says which claims were tested in Chrome and which come from documentation.
The presentation is `site/walkthrough.html`: 17 slides built on the report's own tokens, with a live specimen for
each finding (surfaces in light and dark, type, shadows, easing curves, a working app shell, toasts, and a ⌘K palette).
Serve the folder with `python3 -m http.server` and open `walkthrough.html`. The support table, snippets and sources
on the last slides are copied from the Markdown file above.

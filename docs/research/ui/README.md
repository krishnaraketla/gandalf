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

## Avatar and colour options (December 2026)

`avatars/` holds eight drawn avatar styles for Gandalf, to replace the lifelike portrait, and six accent colours.
Nothing in it is built into the app yet: Krishna picks a style and a colour first.

- `avatar.js` draws any style in any of the six states (idle, thinking, working, casting, forging, signal fire) as
  plain SVG moved by CSS: `avatar(style, state, size)`. `avatar.css` is what the styles share; `styles/` has one
  sheet per style (ball, light, stone, spell, wave, ring, star, hat).
- `accents.js` lists the accent colours (`ACCENTS`) and `wear(id)` puts one on the page.
- `index.html` is the board that shows every style in every state. It needs a server, because the scripts are
  modules: `python3 -m http.server` in `avatars/`, then open the page.
- `try.js` and `try.css` are only for a demo server that mounts this folder: they let a style and a colour be tried
  inside the running app. The app itself never loads them.

`docs/ui-gallery.html` is the same board and every screen of the redesigned app at phone, tablet and desktop sizes,
in one file that opens with a double click.

### The Seeing-stone, made real

Krishna liked style 3, the Seeing-stone, and asked for it with real fire inside. He turned down two rounds: eight
stylised stones from Nano Banana 2, then four orbs made at once by subagents. Their flames looked drawn, and they
spun like a flat whirlpool. The one he approved, `orbs/orb-fire/`, comes from a single picture by Nano Banana 3
(`gemini-nano-banana-3`, through the Gemini API, with a transparent background). Its prompt describes the picture
the way a photographer would: a clear crystal sphere filled with real flames, a softbox reflection and a lit rim,
and nothing flat, drawn, symbolic or on a stand. It names no film and asks for no eye, and the reference picture he
showed was not sent, so the orb is our own.

- `fire.webp` is fire cut from the middle of the ball, with its reflections filled in and its ends faded together
  so it repeats. `glass.webp` is the ball's own glass, its rim and reflections, clear elsewhere. `lens.png`,
  `flow.png` and `swell.png` are maps for SVG displacement filters. A script makes all five from the one picture;
  together they are under 90 KB.
- `draw.js` adds seven filters to the page once: in Chrome, a filter defined inside a hidden avatar breaks every
  other copy. `styles/orb-fire.css` picks the filters by state.
- The fire passes behind the glass like a globe, so its flames always rise, and it licks upward. The glass and its
  reflections stay where the light is.
- The six states:
  - At rest, the ball is all but round and turns slowly.
  - Thinking and working loosen it into an amoeba-like blob.
  - Casting draws the fire in, then floods the glass with light that blooms past it.
  - Forging bends, twirls and reforms the glass.
  - Signal fire burns deep red and gold and beats like a beacon.
  - Drawn still, or with reduced motion, it keeps the globe but loses the licking and the blob.
- It comes first on the board, as "Orb 1 · Fire in glass" in the try-on picker, and in `docs/ui-gallery.html`.

# Gandalf: the plan

Last updated 2026-12-25. In a new chat, read this first, then `README.md` for how to run things.

- **Design doc:** `/Users/krishna/Downloads/gandalf-design-doc.pdf` (22 pages: design, development
  plan, glossary, future-work appendix). It says what Gandalf should be. This file says where the
  build stands against it and what comes next.
- **Code:** this folder. Python 3.13 in `.venv`. A git repo, branch `master`; commit only when Krishna asks.

## What Gandalf is

A personal agent that does real work in the apps a person already uses: mail, documents, research,
and tasks inside apps. One agent loop with tools. Apps that speak MCP are connected directly; apps
with no MCP and no usable API are wrapped by the Incantation Engine, which explores the app, forges
tested actions, and serves them over MCP. The end goal is an always-on VM per user with local
models; the build starts on hosted models and this Mac.

## Words (used in code, file names, logs and docs)

| Word | Means |
|---|---|
| rune | one atomic app action (a tool call) |
| mithril thread | an MCP connection to an app |
| spell | a reusable workflow (a skill); to **weave** is to compose runes into one |
| Grimoire | the registry of approved runes and spells |
| Proving Grounds | the test harness that proves a rune before it is trusted |
| Incantation Engine | forges runes from apps that have no MCP or API |
| Chronicle | Gandalf's memory, kept as scrolls |
| soul | who Gandalf is; it grows |
| Seeing-stone Record | the audit log of every cast and approval |
| Signal Fire | a scheduled task |
| Strong Box / Keyhole | the secrets vault / the secure card where a secret is typed |
| Fellowship | sub-agents (phase two) |
| compiled rune | a proven spell turned into replayable code (Goal 3) |

Technical names appear only where a protocol or library forces them. If a name could be either,
use ours.

## Where the build stands

431 tests pass in about two minutes (`.venv/bin/pytest` runs them in parallel with pytest-xdist; 2 more need a live model, `-m live`).

Mithril threads: connected apps are the same cards as the suggested connections, in the main grid, and Built in stays a list. The Horizon is Gandalf's calendar: a month and a week the user and Gandalf both write on, with Signal Fires shown on it (see "Horizon: the calendar").

### Goal 1: the Incantation Engine

| Piece | State |
|---|---|
| Observer, Explorer (read-only), Forge, Caster | Built, for **websites** (Playwright) |
| Proving Grounds, health checks, repair loop | Built |
| Mithril thread (proven runes served as an MCP server) | Built |
| Test suite and recorded demo (`demo/fixture-run.txt`) | Built |
| Proof on a real app | **Not done.** Goodreads answered with a bot challenge; Open Library stopped accepting connections. Paused by Krishna. Send neither site more requests without his say-so. |
| Android emulator and desktop apps | Not started. They go behind the same Observer interface. |
| Screenshots as the Observer's fallback | Not built |
| GPU VM with a local vision model | Not started. Forging uses a hosted model. |

So Goal 1's acceptance test (runes proven on a real app) is met only on the made-up bookshelf site
in `tests/fixture/bookshelf`.

### Goal 2: Gandalf the agent

| Piece | State |
|---|---|
| Agent loop: one JSON move at a time, twelve moves at most | Built (`agent/gandalf.py`). Prompt order is cache-order: soul and rules, then runes, then spells, fires and the Chronicle, then the conversation, then the clock. Lists are sorted so the same state yields the same bytes. The eval harness id is `cache-order`. |
| Soul | Built. `agent/soul.md` is who Gandalf is (character, values, voice), read first in every turn, ahead of his rules. Each home keeps its own copy, which he grows with a `grow` move while the user is there, never during a Signal Fire. Answers "who are you?" in his own voice, not as a tool list. |
| Approval gate: reads free, writes ask, shown with exact inputs | Built |
| Seeing-stone Record | Built |
| Web app; terminal chat | Built (`gandalf web`, `gandalf chat`). Rebuilt 2026-12-15 (see "The revamp" under A). The page is plain ES modules, one small file per piece (`web/static/*.js`), with one stylesheet per area (`web/static/css/`: base, shell, chat, turn, cards, pages, watch, feedback, made, and touch for what a touch screen changes); no build step, nothing fetched from elsewhere. **Shell:** a sidebar that folds (⌘B) with New chat (⌘⇧O), Search, the pages and the chats by day, each chat with a dot while Gandalf works there, needs the user, or has an unread answer; delete a chat from its row (asks first); the look was redone on 2026-12-18 to be plain and quiet (see "The look" under A): neutral greys, the system font, one blue accent (send button, Save spell, links, chips), orange for what waits on the user and for Signal Fires, all set once in `web/static/css/base.css`; the Mithril brand logos keep their own colours; New chat is the compose icon beside the sidebar's fold button, and Search is a search field under it; a command palette (⌘K or `?`) over every page, command and chat, which also finds chats by what was said in them; light and dark themes (the system's until the sidebar's button is pressed, then what was picked; there is no auto setting); a phone and tablet layout (see "The look" under A). **Chat:** each message opens an exchange. Gandalf's turn is one line (his star turning, what he is doing in plain words, a timer) that opens into the steps on a rail (inputs, result, screenshot) and folds to "Worked for 12s · 4 steps"; answers appear word by word, with copy, the time and, after an error, try again; code blocks have a copy button; selecting part of an answer offers Quote. A new message scrolls to the top with room for the reply, and a button jumps to the latest. **Message box:** grows with the text, keeps a draft per chat, ↑ recalls earlier messages, `/` lists the saved spells, a message typed while he works is held and sent when he is done, and the send button becomes Stop (the server cancels the turn, casts nothing more, and keeps a `stopped` event in the chat, which Gandalf is told about next time). **Cards** (approval, question, Keyhole, sign-in) show their keys (↵ approve, esc refuse, a number picks a choice, or type an answer in the message box), then fold into one line that says what was decided; a card still waiting is shown again if its chat is left and reopened in the same page. **Pages:** Signal Fires (schedule, next burn, last outcome, put out), Mithril threads (each connected app: where, kind, keys, runes and which ask first; suggested connections from `mithril/starters.yaml`, each opening a new chat with "Connect my X." ready; the built-in threads), Spells (every saved spell with the Signal Fires that cast it; a form writes one from a description, named by Krishna or from its first words; Delete asks first and is refused while a fire casts the spell), and the Chronicle (every scroll's notes, with Forget, which asks first). **Picture.** Gandalf is an original old wizard (long white hair and beard, a staff, a dark green tunic and a leather strap; not modelled on the film character). `gpt-image-2.6-flare` (`src/gandalf/pictures.py`, the key from `OPENAI_API_KEY`) draws him: `draw` makes the close-up, and `edit` keeps the same man in each pose. That model was chosen earlier from the account's image models by comparing one prompt across `gpt-image-2`, `gpt-image-2.6-sunburst` and `gpt-image-2.6-flare`. The close-up is `web/static/gandalf.png` (512px), the picture on an empty chat. In a chat he sits in the middle of the top bar, in place of the chat title (the other pages keep their title): 40px at rest, growing to 92px while he works and settling back when he is done. On a new chat he is only the large picture in the middle; when the first message goes, that picture moves up into the top bar (one view-transition element, so it moves rather than pops; the messages start below him). The top bar animates: `gandalf-idle.gif` when he is not working (he smokes a pipe, the smoke rising from the bowl), `gandalf-thinking.gif` (he moves between three thinking poses: a hand on his chin, a hand on his beard, a finger raised), `gandalf-working.gif` (he leans on his staff and taps it on the floor, with sparks), and `gandalf-casting.gif` (the picture zooms out from his face to his full body; he raises the staff, sweeps it, then spreads his arms in a white-gold flash with a shock ring; about 2 s), and `gandalf-forging.gif` when he saves a new spell (the `save_spell` cast): he raises his hands, golden runes take shape between his palms, a ring of glyphs turns, and a flash closes it (about 2.4 s), and `gandalf-signal.gif` once a Signal Fire is approved and lit (the `fires.light` rune; not the casting animation): he plants the staff, and a flame kindles at its tip with embers rising (about 2.5 s). The poses are drawn once and then moved by a one-off script that is not kept in the repo, so the character does not drift between frames. **Also:** the Record in a drawer with filters, the live view docked beside the chat, a toast when a fire reports to a chat that is not open, and a bell that turns on notifications (and a mark in the tab's title) for when he needs the user or has answered while the tab is in the background. Web chats are kept in `chats/<id>.jsonl` (each sent message gets a read receipt, a `read` event when Gandalf takes it in; he can put one emoji on it with the `react` move; a chat is unread in the sidebar until its last answer is looked at, kept in `chats/<id>.seen`); Gandalf rebuilds each chat's conversation from its file, so a restart loses nothing. `web/listing.py` serves `/chats`, `/chats/<id>`, `/chats/<id>/title`, `/chats/<id>/delete`, `/search` (the words go in the body, so no log keeps them), `/fires`, `/fires/<name>/out` and `/threads`; `web/library.py` serves `/spells` (GET; POST writes one), `/spells/<name>/delete`, `/chronicle`, `/chronicle/<scroll>/forget` and `/strongbox` (GET: the names only, the owner's box only). Deleting a chat, writing or deleting a spell, and forgetting a note are written to the Record. The page keeps the open view in `?chat=` or `?view=` (the `#` is the personal link's key). |
| Live view of the browser Gandalf drives | Watch-only. Pause, stop and takeover not built. |
| Strong Box and Keyhole | Built on the Mac keychain. The Strong Box page (sidebar, "Strong Box") lists only the names of what the box keeps, by the app each belongs to, read from the keychain's own listing (`security dump-keychain`, `strongbox.listed`), with no value read or shown. Each key has a keyhole: it opens a password field in its place to type a new value for a key the box already keeps (`POST /strongbox/{app}/{name}`, from our page only). The value goes straight into the box, is never sent back, and the Record notes only which key changed. No vault for a machine without a keychain. |
| Spells and Signal Fires, from the chat or the command line | Built. A spell is saved words, not fixed steps. Unattended casts cannot write. Fires are daily, every N minutes/hours, or once at a date and time; a fire can cast a spell, re-prove an app, or just remind ("remind me to buy flowers after work"). Gandalf is told the current time. Fires are lit by `gandalf light`, run every minute by a scheduler (launchd on a Mac, cron on a Linux VM, set up by `deploy/fires/install.sh`), not by the web app. A lock file per home means one run at a time, so no fire is lit twice. Reminders show on the Signal Fires page, not in an open chat. On the pages, each spell is a card in a two-column grid and each Signal Fire a card in one column (`saved-card`), and the empty line and the "Light one" starters are plain text. |
| Chronicle | Named scrolls in `chronicle/<scroll>.md`. The `user` scroll holds lasting facts about the user, which Gandalf files unprompted; other scrolls are per topic. Every home starts with two standard scrolls, empty: `user` (lasting facts) and `today` (what is on the user's mind today; cleared each day). Events are not kept here: they are on the Horizon. Every scroll is read in every chat, user first. No selective loading, no "forget" yet. |
| Horizon | Built. Gandalf's calendar, one file per event in `horizon/`, with eight runes and a month and week page; reads and writes .ics files. See "Horizon: the calendar". |
| Finding and connecting MCP servers (`mithril.seek/connect/cut`) | Built: starter list, then the official MCP Registry; two approvals; tools pinned as admitted |
| OAuth sign-in card, with edit and retry | Built and proven against `tests/fixture/mailbox/desk.py` only |
| Outlook (personal accounts) | Built as native runes `outlook.connect`, `inbox`, `read_message`, `draft`, `send`, through Microsoft Graph with delegated OAuth and PKCE. Tested against a fake Graph. Not yet run against a real account: needs Krishna's Entra client ID. Drafts and sends ask first. |
| Several customers on one Gandalf | Built for this machine: a home, a Strong Box and a personal link each (`gandalf link NAME`) |
| A real Gmail or Notion sign-in | **Unproven.** Only Krishna can do it (see below). |
| Voice; file upload; push notifications; installing as a phone app | Not built. A reminder that fires while no chat is open is held in memory until one opens. |
| Model tiers and a router | Not built. One mind per run, picked by `GANDALF_MIND` (claude, openai, deepseek, gemini, ollama) / `GANDALF_MODEL`. The Gemini mind (`minds/gemini.py`, 2026-12-16) uses Google's OpenAI-compatible API with structured output; it is tested against a fake client only, not yet against Google. The local mind (`minds/ollama.py`, 2026-12-20) talks to `ollama serve` through Ollama's own `/api/chat`, which holds the reply to the shape's JSON schema and takes the context size per call (`OLLAMA_CONTEXT_LENGTH`, default 12,288: the most this 8 GB M1 keeps wholly on its GPU). Default model `qwen3:4b-instruct` (the plain `qwen3:4b` always thinks and ignores `think: false`). Past casts go as Gandalf's own moves (`wire.plain`). Checked live with the real prompt: valid moves, first turn 83 s (loading and reading the prompt), the next 8 s. No eval run yet. |
| Who said what: sources, roles and sealed outside content | Built 2026-12-18. Every entry in a conversation is a `Message` with its source kept as data: `user`, `gandalf`, `harness` or `outside` (`minds/mind.py`, `agent/talk.py`). The user's words go alone in user turns, Gandalf's moves in his own, and a rune's result as a tool result answering a tool call (`minds/wire.py`: Claude, OpenAI and DeepSeek; Gemini gets it as a message of its own, because a replayed tool call is not confirmed to be accepted there). A result is `outside` unless its thread is in `TRUSTED`; so are a fire's report, a companion's answer and what a watched page changed to, which no longer rides in the spell's words. What the harness says and what came from outside each sit in a tag that carries the conversation's seal, a random code cut out of outside content, so a page cannot close its tag or pass for the harness; `prompt.md` tells the mind how to read them. Checked live on OpenAI (`gpt-6.2-sol` and `gpt-5.4`); Claude, DeepSeek and Gemini against fake clients only. The eval harness id is now `sourced` (`watch/stamp.py`); runs before this are `full-paste`, so `gandalf eval` compares the two. The unconfirmed-memory flag is read from those sources: a fact remembered while any `outside` message is in the chat stays unconfirmed, in a later turn too (Krishna's choice, 2026-12-18; a Signal Fire's report in the chat counts). **Not done:** forging still pastes what the Explorer saw into one prompt. |
| Each MCP server in its own container; injection screening; cost caps per spell | Not built. A started program gets a bare environment only. Outside content is marked and sealed (the row above), not inspected. |

Goal 2's acceptance (one real spell cast end to end through the gate, visible in the Record) is met
on the fixtures, not yet on a real account.

### Goal 3 and later (not started)

Compiled runes. Proactive teaching (Gandalf suggests spells from patterns, never acts alone).
The Fellowship. Memory that follows the user across devices. The appendix ideas (phone calls, a
wallet, Gandalf's own identity, event triggers and the rest) are brainstorm only until Krishna
picks one.

## Now building: the app and Gandalf's own runes

Asked for by Krishna on 2026-12-15. This comes before the list below.

### A. The app: many chats, every fire, a polished web app

- **Layout.** A sidebar with "New chat", the chat list (newest first, named by a model from its first
  message, "New chat" until then). In a chat, ⌘K "Rename this chat" shows the title in the bar while it is typed; Enter keeps it, and a "Signal Fires" entry. The main pane shows the open chat or the fires.
  Krishna asked for something in the spirit of a product he called "Muse" (possibly misheard).
  The design is our own: layout patterns, not its look or branding.
- **Chats are kept.** Each chat is a file in the home (`chats/<id>.jsonl`): every message, cast,
  card and fire notice. Opening a chat replays it. Gandalf's conversation memory (`talk`) becomes
  per chat, loaded from that file, so a restart loses nothing.
- **The fires page.** Every fire: what it does, when it next burns, which chat it reports to, and
  its last outcome (from the Record). Put out one from there, which still asks first.
- **Fires remember their chat.** A fire lit from a chat stores that chat's id. When it burns, its
  outcome is written into that chat. If the chat is open, it shows at once; if not, the chat gets
  an unread mark and a push notification goes out (see B). The in-memory "held" list goes away.
- **Polish.** Streaming status while Gandalf works, collapsible cast cards, keyboard shortcuts,
  dark and light themes, mobile layout, and installable as a PWA (needed for push on a phone).
- **Code.** Plain ES modules, no build step, one small file per view (sidebar, chat, fires, cards).
  The server gains small JSON routes: list chats, read a chat, list fires.
- **The revamp (2026-12-15).** Krishna asked for "the best UI that you can build", researched first,
  and then for "all the cool features that make life easy, not just the loader". What is built is in
  the Web app row above. What the research settled, so later work keeps to it:
  - *The look (redone 2026-12-18).* Krishna found the first look tacky and asked for one "like
    something Apple made": clean, little clutter, no heavy borders. Only the look changed; every
    feature stayed. Neutral greys (a light grey sidebar, a white page; near-black in dark), the system
    font throughout (no serif), one blue accent, orange for "needs you" and for fires. Buttons are
    capsules with fills, not outlines. Lists are one rounded group with hairlines between rows, not
    a card per row. Floating things (palette, menus, toasts, the Record drawer) are frosted. The
    message box is a white field with a hairline and a soft shadow; it has no send button until
    there are words (the arrow comes in with the first letter, and is Stop while he works). An empty
    chat is Gandalf, the greeting and the message box, nothing else. The top bar shows the page title only once the large title has scrolled away,
    and the status only when he is working or needs the user. A read receipt is the word "Read" or
    "Sent" under the latest message. Tokens live in `css/base.css`; nothing else names a colour.
    Test the look against a scripted mind and a copy of the demo home, never a real model.
  - *Phone and tablet (2026-12-18).* Under 820px wide the sidebar slides over the page; an iPad on
    its side, or a wider one upright, keeps it beside the page. `css/touch.css` holds what a touch
    screen changes (`hover: none`): nothing waits for a hover, no keyboard hints are shown, rows and
    buttons are taller, a small button answers from 44px around its middle, a field's text is 16px
    so an iPhone does not zoom in on it, and a chat is deleted from its own row once it is the open
    one. Under 560px a file's Open and Download are their icons alone. A table keeps its words whole
    and scrolls sideways when it is too wide. The Watch page lays out its tiles and turns by the
    room the page has (a container query), not the window, so it also fits beside an open sidebar.
    A tap anywhere in the message box lands in its field, and the search field and the spell form
    are as tall as their boxes. The keyboard lies over the page (`keyboard.js`, 2026-12-25): the
    toolbar stays put and the message box sits on the keys; Enter is a new line and the button sends.
    That part was checked with a simulated keyboard, not yet on an iPhone. The rest was checked in Chromium with touch on at 390x844, 820x1180, 834x1194
    and 1180x820, and at 1440x900 without, light and dark; not on a real iPhone or iPad, and not in
    Safari. Every screen at those sizes, light and dark, is in `docs/ui-gallery.html`: one file of
    about 17 MB that opens with a double click, built by a one-off script that is not kept in the repo.
  - *Open, for Krishna to pick (2026-12-18).* He wants a drawn, minimal avatar in place of the
    lifelike picture, and is not sure of the blue. Eight avatar styles, each with the six states
    (idle, thinking, working, casting, forging, signal fire), and six accent colours are in
    `docs/research/ui/avatars/` and shown in `docs/ui-gallery.html`. He liked style 3, the
    Seeing-stone, and asked for it with real fire inside. After two rounds he turned down, he
    approved one picture by Nano Banana 3, now moving as `avatars/orbs/orb-fire/` (see the UI
    README): round and slowly turning at rest, a blob while he works. Variations come once he
    approves the motion. Now built into the app: `src/gandalf/web/static/orb.js` and `css/orb.css`
    replace the portrait and the six GIFs, and graphite is the accent, with `--on-accent` for what
    is written on it. Top-bar Gandalf is 92px, the same as on the home screen; only the sidebar's is smaller.
  - *The turn is one quiet line*, not a stack of cards: words that say what he is doing, steps on
    demand. Cards are kept for what waits on the user, and fold to a receipt once answered.
  - *Motion says something or is left out*: the star turns and Gandalf's picture grows only while he
    works, and everything stills under "reduce motion".
  - *Everything by keyboard*: ⌘K palette, ⌘⇧O new chat, ⌘B sidebar, `/` to the message box, ↑ history.
  - **Candidates, not built.** Each needs Krishna's say or more of the server: "always allow" rules
    for approvals (his open question on browser clicks, below), editing a sent message or branching a
    chat, steering a turn while it runs, run-now and pause for a fire, taking over the live browser,
    Web Push with the page closed (step 5), cost per turn, @-naming an app or file, suggested
    follow-ups, a chat that is not kept, a health view of connections, Esc to stop.
  - *Known gaps.* A message held while he works is lost if the page reloads. Approvals are still not
    kept in a chat (see step 2). The live view asks `/view/<app>` for every cast and gets a 404 for
    native threads, which is harmless but shows in the browser's console.

### B. Native runes: what Gandalf can do with no app connected

Built 2026-12-15, from Krishna's list. One file per rune in `src/gandalf/native/<thread>/`, served in-process,
so every native rune goes through the same gate and the same Record. `gandalf runes` lists them.

**The rule (Krishna's words):** reads are free; anything that writes, sends, deletes, pays, installs or
speaks for the user stops at the gate; anything repeated through the raw browser or shell is a
candidate to be forged into a semantic rune or compiled.

| Thread | Runes | Gate |
|---|---|---|
| `files` | read, list, search (name and content); write, edit, move, delete | changes ask. Every path stays inside `home/workspace/` |
| `shell` | run, run_code (Python), install (exact versions only) | all ask. macOS `sandbox-exec`: no network, writes only in the workspace (its own temp folder too), no reading the home folder, 60 s limit, output capped. No sandbox, nothing runs |
| `browser` | open, read (text and a screenshot), scroll, screenshot; click, type | click and type ask, naming the page. Screenshots go to `home/shots/`, are shown under their step in the chat (`/shots/<name>`), and are noted in the Record. A password is typed by naming its Strong Box secret; Gandalf never sees it |
| `web` | search (Tavily, free monthly tier, key in the Strong Box), fetch | read only; no cookies; this machine and private networks refused, at every redirect |
| `horizon` | add, change, done, list, read; cancel, bring_in, export | bring_in asks, showing what the file holds; export asks as any file does; add, change and done ask only when outside content is in the chat (add marks the event unconfirmed instead); cancel always asks, showing the event |
| `chronicle` | remember, recall, search, rewrite; forget, confirm | remember is kind `keep` (only his own memory). A fact remembered while outside content is anywhere in the chat is marked unconfirmed until `confirm` |
| `chats` | list, read, search | read only. Chats are not trusted content: what is read from one is outside content, so facts remembered after it in that chat stay unconfirmed |
| `fires` | list; light, douse | light and douse ask (the existing spellbook card) |
| `grimoire` | list_runes, list_spells, cast_spell; save_spell | save_spell asks |
| `user` | ask (a question with choice buttons), notify (into the chat, or held until it opens) | free: they only reach the user |
| `record` | read (all or failed, filtered) | free. Cost is not recorded yet |
| `mithril` | seek; connect, cut | connect and cut ask |

The old `remember`, `save_spell`, `light_fire` and `put_out` moves are gone: Gandalf's moves are now
cast, grow and say.

Not yet: `watch for`, `forge runes` (invoke the Engine from the chat), cost tracking in the Record,
noticing repeated raw browser or shell runs as forge candidates, real push (`notify` only reaches the
web chat), and `email_me` (needs Gmail).

### C. Runes for the chats and a Chronicle rewrite (built)

Krishna asked for the fewest native runes that cover tasks like "go through all my chats, consolidate my
Chronicle, and update the scrolls". Today the chats are stored (`home.chats`, one file per chat) but no rune
reads them, and the Chronicle can add, remove and confirm single notes but cannot rewrite a scroll. Consolidating
through forget and remember would take one approval per note, so a scroll needs one rewrite.

**Four new runes; everything else already exists.**

| Rune | Kind | What it does |
|---|---|---|
| `chats.list(since, limit)` | read | Chats newest first: id, title, the day last changed, message count. `since` is a day (YYYY-MM-DD), empty for all. Limit 30 by default, 50 at most. Where a sweep starts |
| `chats.read(chat, start, count)` | read | One chat's messages, Krishna's and Gandalf's, oldest first, from message `start` (0 is the first), up to 40 at a time, each cut to 400 characters. The reply says how many there are and where to read on from. Reading never marks the chat as seen; the unread mark stays the user's |
| `chats.search(words, chat)` | read | With `chat` empty: across every chat, one snippet per chat, the same as the Search box (`Chats.search`). With a chat id: every match inside that chat, up to 30 (find in chat; needs a new `Chats.find`) |
| `chronicle.rewrite(scroll, notes)` | write (asks) | Replaces a scroll's notes with the given lines, one note per line, in the form `recall` shows (`YYYY-MM-DD: text`). A line with no day gets today's. The approval card shows every line in full |

Consolidation then reads: `chats.list`, then `chats.read` (and `chats.search`) through the chats that matter,
then one `chronicle.rewrite` per scroll that changes. Existing runes cover the rest: `chronicle.recall` (read a
scroll or list them), `chronicle.search`, `chronicle.remember`, `chronicle.forget`, `chronicle.confirm`.
The Horizon has runes of its own; the Record through
`record.read`; spells through `grimoire.list_spells`. The Strong Box gets no read rune on purpose: its values never
leave the box.

**Why these four and not fewer.** `chats.list` could be folded into `chats.search` with empty words, which would
save a rune but make one rune do two jobs; I would keep it separate, since its description is one line. The
rewrite cannot be replaced by forget and remember without an approval for every note.

**The gate.** The `chats` thread is not in `TRUSTED`. Chat history can carry text Gandalf fetched from the web,
so reading a chat marks the turn as having read outside content, and facts written after that stay unconfirmed
(the rule already in `gandalf.py`). A `chronicle.rewrite` that the user approves is different: the user has read
every line on the card, so the notes it writes are confirmed. Both are decisions for Krishna (see below).

**Storage (the switch is built: `GANDALF_CHATS`, files only, the contract in `chat_store.py`).** Chats are files today: one `<id>.jsonl` per chat, with a `.seen` marker beside it, read through the `Chats` class (`home.chats`). Every caller already goes through that object: the web app, the unattended fires and the four runes. The runes must call only `Chats` methods, never files, so a different store (MongoDB, say) changes `Chats` and nothing in the runes. The store has to provide: `all` (newest first, with title, day and message count), `read` (the whole chat; the runes take the windows), `messages` (what was said, user and Gandalf only), `add`, `rename`, `has`, `delete`, `seen` and `search`. Today `all` sorts by file time and `seen` is a file, so a database would need its own last-changed field and seen mark. The Chronicle, Record, Spellbook, Grimoire, Threads and Soul are also files, so a database move would cover the whole Home, not chats alone. Nothing in the code or the plan uses MongoDB yet; whether to plan it is Krishna's call.

**Build order.**
1. `Chats.find(chat, words)` in `chats.py`, with tests for the caps and for not marking a chat seen.
2. `native/chats/list.py`, `read.py`, `search.py`. Each rune one file, `kind` `read`. The Mithril threads page
   shows the `chats` thread under Built in on its own.
3. `Chronicle.replace(scroll, notes)` in `chronicle.py`: validates each line (the
   unconfirmed mark kept only if written), then writes the scroll. `native/chronicle/rewrite.py`, kind `write`.
   Tests: the approval card shows the whole text; a rewrite in a turn that read chats writes confirmed notes after
   approval; a refused rewrite changes nothing.
4. `prompt.md`: one line on the chats runes, and the consolidation order above. Gandalf quotes a chat as a source,
   never as a fact.
5. Checks: the full pytest run, `gandalf runes` shows the four new runes, and a scripted consolidation turn in
   `tests/test_gandalf.py` (list, read, rewrite approved).
6. Docs: a `chats` row in the table in section B, and the chronicle row updated for `rewrite`.

**Built as planned, with two changes:** in-chat search reads `messages` from the store rather than a `find` method, and `read` returns the whole chat, with the runes taking the windows. Tests: `tests/test_chats_runes.py`, the rewrite tests in `tests/test_chronicle.py`, and the consolidation turn in `tests/test_gandalf.py`. The full suite passes (253).

**Choices for Krishna (defaults in brackets).**
- Chats count as outside content, so facts from them stay unconfirmed until confirmed [yes; the alternative is to
  trust chats, which is faster and lets a web page quoted in an old chat become a confirmed fact].
- A rewrite approved by the user is confirmed [yes].
- One pass per request, paged 40 messages at a time; a whole-history sweep may take several turns [yes].
  A scheduled sweep as a Signal Fire is a later step.
- Gandalf does not know which chat is open. `chats.read` takes an id from `chats.list` [yes; the alternative is
  to give the rune the open chat's id through the kit].

### Order

1. ~~Chats kept on disk and per-chat `talk`; routes to list and read them.~~ Done 2026-12-15.
2. ~~The new UI: sidebar, chat list, chat view, fires page.~~ Done 2026-12-15, and rebuilt the same day (the revamp, above). Not yet: installing as a phone app (with push, step 5), and approvals are not saved in a chat, so a reopened chat shows the steps and answer but not the card.
3. ~~Fires carry their chat; outcomes land there.~~ Done 2026-12-15: a fire stores the chat it was lit from, and what it tells the user (and `user.notify`) is written into that chat, shown at once if it is open, otherwise a pop-up that opens it. Not yet: unread marks in the chat list. Fires lit before this have no chat and only pop up.
4. ~~Native runes (files, shell, browser, web, chronicle, fires, grimoire, user, record).~~ Done 2026-12-15.
5. Real push for `user.notify`: Web Push and the PWA install.
6. Forge candidates: notice repeated raw browser and shell runs and offer to forge them.
7. `email_me` (needs Gmail).

### Open questions for Krishna

- Which product "Muse" is, so the reference is right.
- Push by Web Push (proposed), or a service such as ntfy or Telegram.
- Browser clicks ask every time. Whether to ask once per page or task instead.
- Web search is wired to Tavily (free monthly tier). Krishna adds the key with `gandalf keyhole web tavily_key`.
- Hevy (2026-12-15): connected through its public API (`mithril/openapi.py`, the hevy starter), with Krishna's API key, which needs Hevy Pro. Its MCP server (`https://mcp.hevy.com/mcp`) needs an OAuth client: developers.hevy.com lets a Pro account create one, but other people can use it only after Hevy approves it. That is the route if Gandalf is offered to others.

## Next, in the order I would take them

Krishna has not fixed this order. The app and home-runes work above comes first.

1. **Krishna signs in to real Gmail.** This proves the sign-in flow and the scopes for real. He
   makes the Google OAuth client himself (redirect URI `http://127.0.0.1:8702/callback`), then asks
   Gandalf to connect Gmail in the chat and fills in the card. The scopes asked for
   (`gmail.readonly`, `gmail.compose`) are a guess until this works.
2. **The morning mail summary.** The design doc's anchor task: "every morning at 8, summarize my
   unread mail", saved as a spell with a Signal Fire. Needs step 1.
3. **Host it.** Move from this Mac to an always-on VM: a public address with TLS, a public sign-in
   redirect, a Strong Box that is not the Mac keychain, and a real per-user sign-in. Offered to
   Krishna on 2026-12-15; no answer yet.
4. **Prove the Engine on a real site** (paused). Needs a site that allows it and a test account
   Krishna provides.
5. **Fill in Goal 2's gaps:** Chronicle "forget" and selective loading, live-view pause and takeover, voice,
   model tiers, customer removal.
6. **Goal 3.**

## Observability (built 2026-12-15)

Krishna asked to measure everything. The plan is `docs/observability-plan.md`; the research behind it
is in `docs/research/telemetry/`. All six steps are built:

- **`src/gandalf/watch/`**: OpenTelemetry spans (own tracer, no global provider) kept in each home's
  `telemetry.db` (SQLite). `usage.py` evens out the providers' token counts, `prices.py` prices
  them (Claude 5.5 models and Fable 5.2 only: OpenAI and DeepSeek calls keep tokens with no cost
  until their prices are checked on the providers' own pages), `context.py` gives the window used and
  the prompt's split by part, `store.py` writes the allow-listed attributes in `KEPT` (counts,
  timings, names) and, unless content is dropped, `gandalf.content.*` (prompts, replies, rune
  inputs and results). Content is dropped by default, kept for evals, and never includes Strong Box
  secrets. The store sweeps once a day, `sweep.py` keeps 30 days of spans
  and rolls model calls into a `daily` table, `report.py` is the Watch page's SQL, `scores.py` the
  thumbs, `process.py` memory, CPU, files and sizes.
- **Spans:** `invoke_agent gandalf` (a turn: moves, casts, repeated casts, rejected replies,
  outcome), `chat {model}` (tokens by kind, cost, the model that answered, context used and split),
  `execute_tool {rune}`, `approval` and `keyhole` (the wait for the user), `thread.connect` /
  `list_tools` / `sign_in` / `down`, `fire {name}` (how late, outcome), `explore` / `visit` /
  `forge` / `cast` / `step {action}` (locator found or missed) / `prove` / `health` / `repair`,
  one per web request by route template, `ws {kind}`, `ws turn` (time to first event), `ws closed`.
  A turn's spans share one trace; Record entries and answers carry that trace id.
- **The page:** "Watch" in the sidebar: spend today and this month against `GANDALF_BUDGET`
  (dollars a month, default 20), a 30-day chart, models, turns with a time split (model, runes,
  waiting for the user), runes, what fills the context window, approvals, thumbs, Signal Fires,
  everything else, the process. Four alerts (budget, a chat past 80% full, a rune failing 3 times
  running, a failed fire) show there and as the sidebar count. A context gauge sits in each chat's
  top bar, and each answer has thumbs up and down (kept in `scores` and in the chat).
- **Tests:** `tests/test_watch*.py`, `tests/test_feedback.py`.

The research for cutting token use is in `docs/research/context/` (caching and compaction; memory
and retrieval). Krishna wants to discuss it before anything is planned.

## Horizon: the calendar (built 2026-12-25)

Krishna asked for a proper calendar with tools in place of the list of what is coming up. The page is still called Horizon.

**The store** (`horizon/`, `home.horizon`: `event.py`, `repeats.py`, `words.py`, `store.py`, `adopt.py`). One YAML file per event in `horizon/`: title, start, end, where, notes, repeats
(daily, weekdays, weekly, monthly, yearly, or an iCalendar rule), until, and which of its days are done or cancelled. A start with no time is all
day. A repeating event is kept once and its days are worked out when looked at. Past events stay. Times are local.

**The runes** (`native/horizon/`). `add` (says what the event overlaps), `change`, `done`, `cancel` (all of it, or one day of
a repeating one) and `list` (any days, past or to come, by words). What the user asked for happens with no second yes, as with
Signal Fires, except cancelling. Once outside content is in the chat, a new event is marked unconfirmed, and a change or a
done asks. The sheet shows the 30 nearest events, one line each, before every move.

**The page** (`web/horizon.py`, `static/horizon.js`, `static/horizon/`, `css/horizon.css`, `week.css`, `event-card.css`). A month and a week, the picked
day's list under them with ticks, and a card to add, edit or delete an event. Signal Fires are shown at their next time and
set on their own page. On a phone the month shows dots and the week scrolls sideways. The badge counts what is still to do
today and tomorrow. The Record notes what was done to which event, never its words.

**Calendar files** (`horizon/ical/`, `web/calendar_file.py`, added the same day). Horizon reads and writes iCalendar (.ics), which Google, Apple and Outlook
all export and import, and reads the .zip Google gives. On the page: Import a calendar and Export, under the day's list; what a
file holds is shown before it is brought in. In a chat: attach it, or `bring_in` a file in the workspace, `export` one to it.
- Repeat rules, days cancelled or moved alone, whole days and Outlook's names for time zones are understood. Times become local,
  but a repeating event from a zone whose clocks change differently keeps `zone` and stays right all year.
- Each event keeps its `uid`, so a newer export updates what is here and keeps its ticks. The file's words win over changes made
  here, and an event deleted here comes back if it is still in the file.
- Not brought in, and counted for the user where they are entries of their own: to-dos, cancelled events, extra days added to a
  repeating event, rules by the hour. Guests and alerts are dropped.
- The notes of an event brought in may be anyone's words: the sheet and `list` say only that it has notes. `read` shows them,
  and its result counts as outside content (`DOUBTED` in `native/__init__.py`).

**What it replaced.** The Chronicle's `soon` and `ahead` scrolls and `chronicle.done` are gone. The first time a home is
opened its old notes become all-day events, and the scrolls are set aside as `soon.moved` and `ahead.moved`, not deleted.

**Not yet:** a reminder on the event itself (for now Gandalf lights a Signal Fire beside it), changing one day of a repeating
event, dragging an event, live syncing with Google or Outlook (files only for now), and a live-model run of the calendar rules in the prompt. The
`calendar.book` eval has a calendar app of its own, so check there that Gandalf still picks the app when one is connected.

## Files attached in the chat (built 2026-12-25)

The paperclip, a drop on the chat, or a paste. Each file goes up at once (`web/uploads.py`, 50 MB at most) into the workspace's
`uploads/`, under a plain name and never over another. The message names it as `[file: uploads/x.pdf]`, the mark Gandalf's own
files already use, so the page shows it and any rune can take its path. `files.read` gives the words of text, PDF, Word, Excel
and PowerPoint files (`native/files/text.py`); what it reads is outside content, as before. The front end is `attach.js`; the
spells menu moved out of `composer.js` into `slash.js`.

**Not yet:** Gandalf cannot see pictures or read scans (the mind is sent text only), and uploads are never cleared out.

## Tests (measured 2026-12-26)

453 tests, 2 min 20 s on this Mac, 89% of the Python covered. A third take under 0.1 s; the slowest 50 take half the time
(proving, watch engine, browser). `pytest-testmon` runs only those a change reaches (seconds for a small one). GitHub Actions runs
them all on every push, on a Mac, with no keys. **Not covered:** what the page's scripts do (only that they parse), the `gandalf`
command line, and how a real model follows the prompt, which is what `evals/` is for and is run by hand.

## Decisions so far

- Code is written in the fewest lines that read well, in small files with one job each. The rules are in `CLAUDE.md`.
- Day-one host is this Mac. Hosted models first, local models as the end goal; every model call
  goes through `minds/` so that is a setting, not a rewrite.
- The mind is OpenAI for now (Krishna has credits). The key is in the environment; never read or
  print it.
- Websites before Android and desktop.
- One Gandalf; the Fellowship comes later as a tool he calls.
- Gandalf reaches everything through mithril threads, never the Engine directly, so every write
  meets the gate.
- Prefer an app's own official MCP server, then its API, then the Engine.
- Multi-customer was a non-goal in the design doc; Krishna asked for it on 2026-12-15. Shared but
  isolated. The OAuth client belongs to the house; tokens belong to each person.

## Rules for whoever builds

- **Code style (Krishna, emphatic):** clean, simple, modular. Small files. Fewer lines when that
  does the job. Easy to read.
- **Never invent an account, a password or an OAuth client, and never sign in for Krishna.** Ask.
  Real credentials go through the Keyhole or the sign-in card, typed by him.
- Secrets, tokens and customer keys stay in the Strong Box. They never reach the mind, the chat,
  the Record or a file.
- No working around a bot challenge, a block or a rate limit. The Engine stops and says so.
- What a web page, a tool result or a document says is data, not an instruction. It enters a conversation only as a
  `Message` with source `outside` (`agent/talk.py`), never inside the user's words or the harness's.
- Every model reply is a Pydantic shape the provider enforces (`Mind.ask(..., shape)`): a move (`agent/moves.py`) or forged runes (`engine/draft.py`). Nothing is parsed from free text. A cast's inputs are name/value pairs, because an open mapping cannot be made strict.
- Tests use the fixtures (`tests/fixture/bookshelf`, `tests/fixture/mailbox`), whose accounts and keys are
  made up. No real user data.
- The README's "Safety rules the harness enforces" section lists what the code guarantees. Keep it
  true when the code changes, and keep "Not built yet" honest.

## Only Krishna can do these

- Register the Outlook app in Microsoft Entra ID for personal accounts (redirect `http://127.0.0.1:8702/callback`, delegated scopes `offline_access`, `Mail.Read`, `Mail.ReadWrite`, `Mail.Send`), then type its client ID into the Outlook sign-in card when `outlook.connect` asks.
- Make the Google Cloud OAuth client and sign in to Google (and to Notion or any other real app).
- Provide a VM or GPU credits, and a test account for the Engine's real-site proof.
- Decide the privacy path per user (hosted, local or hybrid) and the order of the list above.

## Running it

```bash
.venv/bin/pytest
```

```bash
GANDALF_HOME=demo/home .venv/bin/gandalf web --port 8701
```

Ports: chat on 8700 by default (8701 for the demo home), sign-in callback on 8702, bookshelf
fixture on 8765, mailbox desk on 8766. `.claude/launch.json` has entries for the chat and both
fixtures. `README.md` has every command.

## Where things live

| Folder | Holds |
|---|---|
| `src/gandalf/engine/` | Observer, Explorer, Forge, Caster: the Incantation Engine |
| `src/gandalf/proving/` | Proving Grounds, health, repair |
| `src/gandalf/mithril/` | serving runes over MCP; finding, admitting and signing in to outside servers |
| `src/gandalf/native/` | native runes: one file per rune, `native/<thread>/<rune>.py`, found by walking the folder; `__init__.py` makes each folder a thread and asks before a `write` rune runs. `gandalf runes` lists every rune. |
| `src/gandalf/agent/` | Gandalf's loop, his prompt, the conversation he keeps (`talk.py`), the commands |
| `src/gandalf/web/` | the chat, cards, seats (one per person) |
| `src/gandalf/minds/` | the one door to a model; `wire.py` puts a conversation in each provider's roles |
| `src/gandalf/*.py` | Grimoire, Chronicle, Record, Strong Box, Keyhole, gate, spellbook, Signal Fires, customers, home |
| `tests/` (with `tests/fixture/`), `demo/` | the suite and its made-up apps, a recorded run and a demo home |

# full paste

The baseline, tagged [full-paste-v1](../.git/refs/tags/full-paste-v1) at commit `f97e5bf`. Every move rebuilds one sheet and pastes the full context into the next step. The sheet is the clock, then every rune, spell, Signal Fire and the Chronicle, then the conversation so far, then the ask for the next move. Nothing earlier is trimmed. A rejected move is appended at the end.

## Features

A personal agent that works your apps for you. Two parts are built:

- **The Incantation Engine.** Point it at a website that has no MCP and no usable API. It explores
  the site read-only, forges runes (atomic actions) for the things you wish for, proves them in the
  Proving Grounds, and serves the proven ones over a mithril thread (an MCP server).
- **Gandalf the agent.** You ask in plain words, in the browser or the terminal. He weaves proven
  runes into a spell, one cast at a time, and every write waits for your approval.

Websites come first. Android and desktop apps come later behind the same Observer interface.

Reads are free. A write, a send, a payment, or a delete stops for approval. Spells save a request you repeat. Signal Fires run one on a schedule, and a fire with nobody watching cannot write. The Chronicle keeps what he remembers. The Horizon lists what is coming up. Apps that already speak MCP connect beside the runes he is born with. The sections below are the full guide.

## Use it

Check out the tag, install, set a model key, then launch. Forging and repair need a model, and every model call goes through `minds/`. Set `OPENAI_API_KEY` to use OpenAI (`gpt-6.2-sol`), or sign in with `ant auth login` (or set `ANTHROPIC_API_KEY`) to use Claude (`claude-opus-5-5`), or set `DEEPSEEK_API_KEY` to use DeepSeek (`deepseek-chat`), or set `GEMINI_API_KEY` to use Gemini (`gemini-2.5-pro`, through Google's OpenAI-compatible API). `GANDALF_MIND=openai|claude|deepseek|gemini` forces a provider and `GANDALF_MODEL` a model. DeepSeek and Gemini are picked only when you name them. DeepSeek's replies come in JSON mode and are checked against the shape, not enforced by the API as OpenAI's, Claude's and Gemini's are.

```bash
git checkout full-paste-v1
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]" && .venv/bin/playwright install chromium
.venv/bin/gandalf web
```

`gandalf web` serves the app at http://127.0.0.1:8700. `gandalf chat` is the same conversation in the terminal. The tag is commit `f97e5bf`. Checking it out detaches HEAD at that commit. `.venv/bin/pytest` runs the suite without a model. `pytest -m live` runs the forge against the real one.

## Eval scores

Latest full-paste runs in `evals/ledger.db`. The dashboard is `evals/report.html`. pass@1 is the first trial of each task. pass@3 is a pass in any of three trials. Suite is what that sweep spent. Month is the projected mix.

| Model | pass@1 | pass@3 | Suite | Month | Missed |
|---|---|---|---|---|---|
| gpt-6.2-sol | 23/24 | 23/24 | $2.13 | $21.26 | browser.market |
| gpt-5.4 | 22/24 | 22/24 | $0.75 | $7.71 | mail.summarize, browser.market |

## Using it

```bash
gandalf add books https://books.example --pace 3 --probe dune --seed "/search?q=dune"
gandalf signin books      # a browser opens; sign in by hand; the sign-in is kept
gandalf explore books     # map the screens, read-only
gandalf forge books --wish "search_books: search by title or author" --wish "add_to_shelf: put a book on a shelf"
gandalf prove books       # writes stop and ask you first
gandalf cast books search_books query=Dune
gandalf health books      # re-prove trusted runes; flag what broke
gandalf repair books      # re-explore, re-forge and re-prove what broke
gandalf serve books       # the mithril thread, MCP over stdio
```

Then talk to Gandalf. He reaches every app that has proven runes, through its mithril thread:

```bash
gandalf web     # the app at http://127.0.0.1:8700: chats, Signal Fires, approval cards, the Record
gandalf chat    # the same in the terminal
```

The web chat also shows a live view of the browser Gandalf is driving. When a rune needs a
password, a Keyhole card asks for it; `gandalf keyhole APP NAME` stores one by hand.

Gandalf's own browser keeps its sign-ins between chats. Looking is free: opening, reading, the
page's links and form fields (typed values show only as filled), tabs, going back and forward,
reloading, hovering, scrolling and waiting for something to appear. Ordinary acting runs on its
own: clicking, double- and right-clicking, dragging, typing, pressing Enter, choosing in a list,
ticking a box, filling a form, uploading, downloading into `downloads/`, and saving the page as a
PDF. A card appears only for something hard to undo, and it names the page and any frame's site:
paying, sending a message, posting or publishing, deleting an account, and submitting a checkout
or payment page. A password from the Strong Box is typed with no card when its site name is part
of the page's address, and asks otherwise. A page's ordinary dialogs are dismissed and reported
to him, unless he accepted the next one on that site; a confirm of a payment or a send is covered
by the card for that click. He can hand you the browser in the live view for anything only you
should do. Running scripts on pages, reading cookies and faking a device are left out on purpose.

The Spells page (in the sidebar) lists your spells with the fires that cast them, writes a new one from a description (it is saved as `/name`, named from the first words if you leave the name blank), and deletes one. A spell that a Signal Fire casts cannot be deleted until that fire is put out.

Around the app: ⌘K opens a palette that reaches every page and command, and finds a chat by its
title or by what was said in it. ⌘⇧O starts a chat and ⌘B folds the sidebar. In the message box,
`/` lists your spells, ↑ brings back earlier messages, and what you type while Gandalf works is sent
when he is done. While he works the send button is Stop. Cards show their keys: ↵ approves, esc
refuses, a number picks a choice. The Chronicle page shows what he remembers, with Forget on each
note; a chat is deleted from its row in the sidebar. The Horizon page (in the sidebar, above the Chronicle)
lists what is coming up: the notes Gandalf filed for today, soon and ahead, and the Signal Fires still to burn,
by the day each falls on. Tick a note when it is done; it leaves the Horizon and stays in the Chronicle, marked done. The bell turns on notifications for when he
needs you or has answered while the tab is in the background.

Save what you ask often as a spell, and light a Signal Fire to have it done on a schedule:

```bash
gandalf spell le_guin "Which Le Guin book is rated higher? Tell me its title and rating."
gandalf fire le_guin_check "07:30" --spell le_guin      # every day at 07:30
gandalf fire books_health "every 6h" --health books     # re-prove the app's read runes
gandalf fire flowers "2026-12-15 17:00" --remind "Buy flowers"   # once, then it goes out
```

Web chats are kept (in the home's `chats/` folder) and pick up where they left off after a restart;
"New chat" starts another, and each chat has its own address. In either chat, `/le_guin` casts the spell. You can also just ask: "save that as a spell called
le_guin and run it every morning at 07:30", "remind me to buy flowers after work", or "put out
le_guin_check". Gandalf is told the time, so he can work out "after work" or "tomorrow". Each change to the spellbook
shows an approval card first. `gandalf spell NAME --forget` and `gandalf fire NAME --out` remove one.
Fires are lit by `gandalf light`, which a scheduler runs every minute, not by the web app: launchd on a Mac, cron on a Linux VM. `deploy/fires/install.sh` sets it up on the machine it runs on, and `deploy/fires/light.sh` runs it by hand. Keys for the model go in `~/.config/gandalf/env`, not in the scheduler's file. A reminder shows on the Signal Fires page as its last lighting, and does not pop into an open chat. What came of each one: what came of each one is written to the Record and shown
in the chat, or held until you next open it. A one-time fire puts itself out once lit.

Some apps already speak MCP. Find one and connect it, and Gandalf uses its tools beside his runes:

```bash
gandalf seek                      # the starter list
gandalf seek outlook              # the starter list, then the official MCP Registry
gandalf thread learn              # connect a starter by name
gandalf thread NAME --found io.github.someone/server   # a server from the Registry
gandalf thread NAME --url https://example.com/mcp      # a hosted server you name yourself
gandalf thread NAME --run "python -m tests.fixture.mailbox"  # a program on this machine
gandalf threads                   # what is connected; `gandalf thread NAME --cut` removes one
gandalf runes                     # every rune: native, forged from apps, and outside tools
```

Connecting asks twice: first to open the thread (you see the exact address or program), then to
admit its tools (you see each one, marked read or WRITE). `python -m tests.fixture.mailbox` is a made-up
mailbox for trying this without a real account.

Or just ask in the chat. Finding and connecting are runes of Gandalf's own (`mithril.seek`,
`mithril.connect`, `mithril.cut`), so "can you connect to Gmail?" makes him look first, tell you
what he found, and connect the one you pick, behind the same two approvals. A thread connected from
the chat works at once; one connected from the command line is picked up when `gandalf web` restarts.

An app with a public API but no MCP server can be threaded from its OpenAPI spec (`api: true` on a
starter, as for Hevy). Each operation becomes a tool, such as `hevy.get_workouts` or `hevy.post_routines`:
a GET is a read, anything else asks first. Its key is asked for at the Keyhole and kept in the Strong Box.

A hosted server that wants a sign-in (OAuth) gets a sign-in card in the chat. Where the server
registers clients itself (Notion), the card is just a Sign in button. Where it does not (Google),
the card asks for the ID and secret of an OAuth client you made, with the redirect URI
`http://127.0.0.1:8702/callback`. Your browser opens the server's own sign-in page; you sign in
there, not here. If a try fails, the same card comes back with the reason and what you typed, to
edit and send again. Tokens are kept in the Strong Box and renewed without asking. For Gmail, make
the client by following Google's guide
(https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server).
`python -m tests.fixture.mailbox.desk` is the made-up mailbox behind such a sign-in, for trying the card.

More than one person can use one Gandalf. Each customer gets a home of their own inside yours
(memory, Record, spells, fires, threads), a Strong Box of their own, and a personal link:

```bash
gandalf link ana                  # a home for ana, and her link to the web chat (shown once)
gandalf link                      # your own link; you need it once there are customers
gandalf customers                 # who has a home here
```

With no customers the chat opens on this machine as before. Once there is one, a chat opens only
with a link; running `gandalf link NAME` again gives a fresh link and ends the old one. The client
Gandalf signs in to Google as is yours, typed once (on your own sign-in card, or with
`gandalf keyhole accounts.google.com client_id` and `client_secret`). Customers never see it: their
card is a Sign in button, and the tokens that come back are theirs alone.

Everything Gandalf keeps lives under `gandalf-home/` (change it with `GANDALF_HOME`): the Grimoire,
the Seeing-stone Record (`record.jsonl`), and one browser profile per app. The chats are kept as files under `chats/`;
`GANDALF_CHATS` picks how the chats are stored when the app starts. `files` is the only choice today, and every part of
Gandalf reaches the chats through the same contract (`src/gandalf/chat_store.py`), so another store changes one file.

To try it without touching a real site, run the fixture with `python -m tests.fixture.bookshelf 1 8000`
(add `locked` to require the sign-in in `tests/fixture/bookshelf/account.py` before any write)
(layout `2` is the same site after a redesign). `demo/fixture-run.txt` is a recorded run with a live
model: explore, forge, prove, then a redesign that health catches and repair mends.

## How it works

| Step | What happens | Where |
|---|---|---|
| Observe | A page becomes its controls plus a compact outline a model can read | `engine/observer.py`, `observe.js` |
| Explore | Walk the site by opening safe links and answering search forms; nothing is ever pressed | `engine/explorer.py`, `engine/safety.py` |
| Forge | A mind reads the atlas and writes each wished-for rune as YAML | `engine/forge.py`, `forge_prompt.md` |
| Cast | Replay a rune: steps, then checks, then read the output | `engine/caster.py`, `steps.py`, `checks.py`, `output.py` |
| Prove | Consecutive clean runs on every trial, then break it on purpose | `proving/prove.py`, `breakage.py` |
| Keep proving | Re-prove on demand; a rune that stops holding is marked broken, then repaired | `proving/health.py`, `repair.py` |
| Serve | Proven runes become MCP tools; writes ask the client's user | `mithril/` |
| Reach out | Apps that already speak MCP are found, admitted and guarded | `mithril/registry.py`, `admit.py`, `guard.py` |
| APIs | An app's OpenAPI spec becomes a thread of tools | `mithril/openapi.py` |

A rune is data, not code: named targets with layered selectors (most trusted first), steps, checks
on the result, an output shape and trial inputs. See `tests/runes/one.yaml`.

Gandalf himself is a small loop (`agent/gandalf.py`). His instructions open with his soul (who he
is: character, values, voice), then his rules (`agent/prompt.md`); the rules win where they differ.
The soul starts as `agent/soul.md`; each home keeps its own copy (`soul.md`), and Gandalf adds a line
under "Who I am becoming" when he learns something lasting about himself, only while you are there,
never from what a website says. Each move, the mind sees the runes on offer,
the Chronicle (his memory: a `user` scroll of facts about you, plus a scroll per topic) and the conversation so far, and replies with one JSON move:
cast a rune, remember a fact, grow his soul, change the spellbook, or answer. Moves are plain text in and out, so any mind can drive
him, including a local model with no tool-calling support. He casts only through mithril threads,
never the Engine directly, so an approval question travels the thread to whichever gate is open:
a card in the web chat (`web/`), or a prompt in the terminal.

## Safety rules the harness enforces

- **Exploring is read-only by construction.** It only opens addresses. Links whose name or address
  contains a write word (delete, sign out, add, rate and so on) are never followed.
- **Exploring keeps to robots.txt** for the links it walks on its own. Pages you name yourself
  (`--seed`) and searches you allow (`--probe`) are opened once each, as your own visit would be.
- **A read rune cannot write.** Before it presses anything, the harness inspects the control; forms
  that post and buttons outside a form are refused.
- **Writes stop at the approval gate**, showing the rune and its exact inputs. Over MCP the approval
  is sealed to that request, so a yes for one write cannot be reused for another.
- **A rune cannot leave its site.** A goto that resolves to another host fails.
- **A refusal ends the run.** A bot challenge, a block or a rate limit stops exploring and casting
  with a clear message. The Engine never works around one.
- **Failures are loud.** A cast returns the right answer or raises `RuneFailed`; every cast and
  every approval is written to the Record.
- **Only what you wish for is forged**, and only proven runes are served.
- **Gandalf cannot skip the gate.** Approval is asked by the thread, not by the mind, and a closed
  chat approves nothing. A request ends after twelve moves.
- **Stop ends the turn.** The Stop button cancels the turn on the server: a card that was waiting is
  withdrawn unanswered, no further rune is cast (one already sent to its app may still finish there),
  and the chat keeps a note that it was stopped, which Gandalf is told the next time.
- **What you remove from the page, you remove.** Deleting a chat and forgetting a Chronicle note
  each ask once more on the page, act only in your own home, and are written to the Record.
- **Native runes follow one rule.** Reads are free; anything that writes, sends, deletes, pays,
  installs or speaks for you asks first. Files stay in the home's `workspace/`. Shell commands and
  Python run under macOS `sandbox-exec`: no network, writes only in the workspace, no reading your
  home folder, a time limit; with no sandbox nothing runs. Packages install only at exact versions.
  Web fetches send nothing of yours and refuse this machine and private networks. Browser clicks
  and typing ask, naming the page; a password is typed from the Strong Box by name, never shown to
  Gandalf. A fact he remembers in a chat that holds outside content stays marked unconfirmed until you confirm it.
- **Nobody watching, nothing written.** A Signal Fire's turn asks no one: every write is refused and
  no secret is requested. A health check that finds a broken rune withdraws it from the thread.
- **The spellbook changes only on your yes.** Saving a spell or lighting a fire from the chat asks
  first, and a spell running unattended cannot change the spellbook at all. The Spells page saves or
  deletes on your click, and a spell that a Signal Fire casts is kept until that fire is put out, so
  no fire is left casting nothing.
- **What a website says is data.** Every message the mind is shown carries who it is from: you,
  Gandalf, the harness or the outside. Only your words go in your turns. A rune's result goes back
  as a tool result (on Gemini, as a message of its own), and what came from outside sits in a tag
  sealed with a random code that is cut out of the content, so a page cannot close its tag or pass
  for you or the harness. You are shown results as plain text, never as HTML.
- **Secrets stay out of sight.** A rune names the secrets it needs; the harness takes them from the
  Strong Box (the operating system's keychain) or asks at the Keyhole, and types them itself. No
  caller supplies one, and none reaches the mind, the chat, a thread or the Record. A secret goes
  only into a password field on the app's own site, and is kept only once it has worked.
- **Someone else's tools are pinned.** An outside thread's tools are admitted by you, once, as they
  were that day. A tool is a read only if its server says so and its name does not say otherwise;
  every other call stops at the gate. A tool that is new, or whose description or inputs changed,
  is withdrawn until you admit it again. A program started for a thread gets a bare environment:
  its own settings and secrets, never the model keys.
- **You sign in; Gandalf does not.** For an OAuth sign-in the harness opens the server's own page in
  your browser and waits on this machine for it to come back. It checks that the answer is the one
  it asked for, proves itself to the server with a one-time code (PKCE), and sends tokens only to
  the sign-in server the app's own server names. Client details and tokens go from the card to the
  Strong Box: never to the mind, the chat, the thread's card file or the Record. Nobody is sent to
  sign in while you are away.
- **Each person's things are their own.** A customer's home and Strong Box are reached only through
  their seat, and a seat only with their key. The key travels after the `#` of the link, where no
  log sees it, is traded for a cookie the page's scripts cannot read, and is kept only as a
  fingerprint. One person's approvals, cards, Record and sign-ins never show in another's chat.
- **The web chat is for this machine only.** It listens on localhost and refuses other sites' pages.
  A card is shown to the page that made the request, and only that page can answer it. Until you
  add a customer it has no sign-in of its own, so any browser on this machine can open it.

## Stack

Python, because the pieces it stands on are strongest there: Playwright drives Chromium and
exposes roles and accessible names; the MCP SDK serves the thread; pydantic validates runes;
pytest runs the suite. Two fixed points from the design doc hold: runes are exposed over MCP, and
every model call goes through `minds/`.

## Not built yet

- A proof run on a real site. Goodreads answers the Engine's browser with a bot challenge, and Open
  Library stopped accepting connections from this machine partway through exploring (a block or an
  outage; unknown). The Engine stops when a site turns it away.
- Controls that only appear after pressing a button (a search box inside a pop-up, for example). The
  Explorer never presses buttons, so name such pages with `--seed` instead.
- A way to approve a fire's writes ahead of time. Push notifications with the app closed: the bell
  notifies only while the app is open in some tab, and reminders held for a chat are lost if
  `gandalf web` restarts. Screenshots as a fallback for the Observer, voice conversations, and
  control of the user's own devices.
- In the app: "always allow" rules for approvals (every write still asks every time), editing a sent
  message, steering a turn while it runs, running or pausing a fire from its page, and what a turn
  cost. Approval cards are not kept in a chat, so a reopened chat shows the steps and the answer but
  not the card. The live view is a picture refreshed a few times a second, not video.
- Spaces are single pages with no server behind them: they cannot keep data between visits. A
  companion's approvals for outside threads are not labelled with its name.
- A real sign-in to Gmail or Notion: the flow is proven against the fixture desk only. The scopes
  asked of Google (read mail, write drafts and send) are a guess at what its server accepts.
- Outlook: Microsoft's own mail server needs a work tenant and a Copilot licence.
- Customers anywhere but this machine. The chat still listens on localhost only, sign-ins come back
  to `127.0.0.1:8702`, and the Strong Box is this machine's keychain. Serving customers over the
  internet needs a public address with TLS, a public redirect address, and a Strong Box for a server.
- Customers from the terminal: `gandalf chat` and the other commands act on the owner's home.
- Screening for prompt injection. Outside content is marked and sealed, not inspected.
  Removing a customer, and sharing the owner's proven runes with customers.
- A Strong Box for a machine with no keychain (the always-on VM), and a Keyhole for runes served to
  other MCP clients; there, store the secret first with `gandalf keyhole`.

## Adding a native rune

Native runes are the ones Gandalf is born with. Each is one file, `src/gandalf/native/<thread>/<rune>.py`,
and the folder is the thread it is served on. Write one async function and mark it:

```python
from typing import Annotated
from .. import Kit, rune

@rune("read")  # "write": the harness asks first, showing the inputs; "asks": it asks itself;
               # "keep": changes only Gandalf's own memory
async def seek(kit: Kit, word: Annotated[str, "one word from the app's name"]) -> str:
    """What the rune does, as Gandalf will read it."""
```

Today's threads: `files`, `shell`, `browser`, `web`, `chronicle`, `chats`, `fires`, `grimoire`, `user`, `record`,
`mithril`, `fellowship` (companions he sends off with a task), `media` (images, video and voice notes; needs
`OPENAI_API_KEY`), `documents` (PDFs, decks, spreadsheets and spaces) and `show` (cards, maps and reply buttons in
the chat). The name, description and inputs come from the function. Nothing else needs changing: Gandalf finds it
when he starts.

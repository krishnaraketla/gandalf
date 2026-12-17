# Why Gandalf's browser looks like screenshots, and how Muse shows a moving mouse

Research date: 2026-12-16. Question: Meta Muse shows a live browser where you can see the mouse
move and the page navigate. Gandalf's live view looks like stills. How does each one work, and
could Gandalf do what Muse does?

Gandalf's half is from this repo. Muse's half is from Meta's own pages where those exist.
"(unverified)" marks a third-party write-up or a client that is not Meta's. "(inference)" marks
reasoning from those sources, not something Meta stated.

## Summary

- **Gandalf's live view is a JPEG, replaced on a timer.** The panel is an `<img>`. About once a
  second the page asks `/view/browser` and the server answers with one Playwright screenshot
  (`page.screenshot`, JPEG quality 55). That call is Chrome's one-shot `Page.captureScreenshot`.
  There is no screencast, and the chat websocket never carries image bytes.
- **The picture has no pointer.** The browser is headless Chromium. Clicks are DevTools mouse
  events (`locator.click()`). Headless Chrome does not paint a cursor for those, and Gandalf
  never draws a fake one. Between actions the page is still, so the next JPEG looks identical.
  A navigation shows up as a jump to the next still.
- **Muse, as Meta describes it, is a real Chromium on a Linux computer you can watch and take
  over.** The product page calls this Muse Secure VM. The safety post says the browser sits
  behind a virtualization layer, a broker outside the agent holds the Chrome DevTools connection,
  and the agent reads an accessibility-tree snapshot. Meta has not published the frame format or
  how the pointer is drawn.
- **The look the user describes matches a continuous display plus a pointer.** The usual
  techniques are a VNC/WebRTC stream of a virtual desktop (the OS cursor is in the pixels) or
  Chrome `Page.startScreencast` plus a cursor drawn on top, because a headless page has none.
  A third-party Muse client (useapi.net, unverified as Meta's protocol) watches the browser as
  noVNC, which is the first of those.
- **Gandalf could do the same without a new browser.** Open a DevTools screencast on the
  Playwright page that already exists, push the frames, and draw a cursor. A faster loop of
  `page.screenshot` would stay choppy and still cursorless. The hard parts are listed at the end.
  This note does not implement any of it.

## 1. What Gandalf does today

### The panel is an image that polls

The live view is `<img id="view">` inside `<figure id="live">` in `src/gandalf/web/page.html`.
`src/gandalf/web/static/live.js` owns it.

When a rune is cast, the chat websocket delivers a JSON event `{type: "cast", rune: ...}`.
`src/gandalf/web/static/app.js` calls `live.watch(event.rune)`. `watch` takes the part before the
dot (`browser.click` becomes `browser`) and starts a timer. The timer does this:

```js
picture.src = `/view/${app}?${Date.now()}`
```

every 900 ms while Gandalf is driving, and every 350 ms while the user has taken the browser
over. Each assignment is a new HTTP GET. The query string is only there so the browser does not
reuse a cached JPEG (`cache-control: no-store` is also set on the response).

The websocket at `/chat` (`src/gandalf/web/app.py`) sends chat events: the user's message, cast,
result, say, errors, cards. It does not send pixels. `live.stop()` at the end of a turn clears
the timer and leaves the last JPEG on screen.

### Each request is one screenshot

`GET /view/{app}` in `src/gandalf/web/app.py` (`view`) looks up the seat's Playwright session and
returns:

```python
await session.page.screenshot(type="jpeg", quality=55)
```

Playwright implements `page.screenshot` as a single Chrome DevTools call,
`Page.captureScreenshot`: one JPEG of the viewport, then the call is done. Chrome also has
`Page.startScreencast`, which pushes a frame whenever the page changes and expects an ack per
frame. Nothing in this repo calls it. A search for `startScreencast`, `captureScreenshot`, and
`screencast` in `src/gandalf` hits only the one `mouse.move` noted below.

### The browser is headless, and clicks do not draw a cursor

`src/gandalf/native/browser/__init__.py` starts it with:

```python
playwright.chromium.launch_persistent_context(..., headless=True, ...)
```

`browser.click` (`src/gandalf/native/browser/click.py`) calls `found.click()` after approval.
Playwright turns that into DevTools `Input.dispatchMouseEvent` at the element's coordinates.
Those events hit the page. They do not move an operating-system pointer, and headless Chromium
does not paint a cursor into the framebuffer. Gandalf does not inject an overlay cursor, a click
ripple, or `Page.setInputVisualization`.

The only `page.mouse.move` in the repo is in `act` (`src/gandalf/web/app.py`), and only after the
user has taken over and is scrolling: move to the pointer's share of the picture, then
`mouse.wheel`. That still leaves no cursor in the JPEG.

So the panel looks like screenshots because it is screenshots. While the agent is thinking, the
page is unchanged and the 900 ms poll repeats the same picture. When a click or navigation
finishes, the next poll shows the new page as a jump.

### The thumbnails under a step are a second set of stills

`shot()` in `src/gandalf/native/browser/__init__.py` writes
`shots/YYYYMMDD-HHMMSS-microseconds.jpg` (JPEG quality 60) and notes it in the Record.
`browser.read` and `browser.screenshot` call it. `src/gandalf/web/static/turn.js` shows that file
under the step. Same mechanism as the panel: one JPEG after the action, not a stream. The panel
does not display these files. It takes its own screenshot on each poll.

### What the user can do in the panel

`POST /view/browser/act` accepts take, give, click, scroll, type, key, goto, and back, and only
while `session.held` is set (take sets it). Coordinates are a fraction of the viewport, mapped
through `page.viewport_size` (default 1280×720). Typing is not written to the Record. This is
how Take over works. It does not change the picture from stills into video. It only polls faster.

## 2. What Muse is doing

Two different Meta products get called "computer use." The consumer agent (Muse, muse.ai) is the
one with the live browser. The Model API computer tool is a separate, screenshot-in / actions-out
protocol and does not run a browser for you. They are easy to mix up. Only the first one matches
"I can see the mouse move."

### Published by Meta

**A computer with a browser, shared with the user.** The product page
([ai.meta.com/muse](https://ai.meta.com/muse/)) describes Muse Secure VM as a persistent, isolated
Linux computer with a full browser, storage, CPU, and memory. You and the agent both use it, and
you can intervene.

**You watch it and you can take it.** The help article
[How your Muse agent browses the web](https://www.meta.com/help/superintelligence/2124746764949121/)
says Open browser in the chat opens a viewing window, Take control pauses the agent, and Stop
the task ends it. A Chrome extension is a second mode: Muse drives a tab group in your own
Chrome, and you watch that window. Clicking the page, pressing Esc, or moving the tab out of the
group pauses it.

**How the agent drives it.** The safety post
[How We Built Safety Into Muse](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)
(8 September 2026) says:

- "Muse has a real up-to-date Chromium based browser running behind a virtualization layer.
  Users can see what Muse is doing in the browser and take over at any time."
- CDP access sits in a broker outside the agent's runtime cell. The agent gets a narrow
  interface to that broker.
- A browser sub-agent reads an accessibility-tree snapshot, not the raw DOM. It cannot run
  JavaScript in the page, and Chrome DevTools are disabled. While you hold the browser, or
  while the credential store is filling a form, the agent is paused.
- Passwords are captured in a client UI, stored in `authd` outside the agent cell, and injected
  into the page. The model does not see them.

**The Mac app is a different surface.**
[How Muse works with your Mac](https://www.meta.com/help/superintelligence/1126304576638594/)
says the Mac app asks for Accessibility so the agent can click and type, and for Screen Recording
so it can screenshot the app it is working in. On that path you are watching your own Mac, and
Accessibility events move the real pointer. The screenshots are for the model. This is not the
in-chat viewing window.

**What Meta has not published.** No engineering note from Meta describes the viewing window's
transport (VNC, WebRTC, CDP screencast, or something else), the frame rate, or whether the
pointer is the display's cursor or one they draw. The safety post says users can see the browser.
It does not say how the pixels get to the app.

### Not the consumer viewer: the Model API computer tool

[Build a computer-use agent](https://dev.meta.ai/docs/computer-use) (Meta Model API) is an
observe-act loop for people building their own agent. The model returns `click`, `type`,
`scroll`, and similar actions. The application executes them and sends back one screenshot.
Meta's docs say there is no server-side virtual machine and the model never touches a screen.
That protocol produces the same kind of picture Gandalf already shows: a still after each step.
It is not the Muse app's live browser.

### Third-party, and what it suggests

**A filesystem dig (unverified).** [Inside Muse's browser stack](https://mouse.dev/blog/muse-browser/)
(Peter James, 28 September 2026) reports strings and paths from a Muse filesystem: a Rust
`browser-broker`, a pool of browser machines, CDP input dispatch, accessibility-tree names
(`AxSnapshot`, `AxResolve`), and a viewer socket per broker (`browser-broker`,
`cron-browser-broker`, `proactivity-browser-broker`). The author says these show the shape of
the system and do not establish every implementation detail. The post does not name the video
protocol or a cursor overlay.

**A third-party viewer that speaks VNC (unverified as Meta's wire protocol).**
[useapi.net](https://useapi.net/docs/api-muse-v1) describes itself as a third-party API for Meta
Muse. Its
[viewer docs](https://useapi.net/docs/api-muse-v1/post-muse-chats-chatId-browser-taskId-viewer)
say the hosted page loads noVNC and opens a WebSocket whose binary frames are RFB (the VNC
protocol), both ways: the browser's screen down, mouse and keyboard up. Picture quality is a
VNC-style pair, quality 0–9 and compression 0–9. The display follows the viewer window. One
viewer at a time, because "the account has one browser display." This is useapi's client. It is
evidence that a public integration treats the Muse browser as a live framebuffer. It is not
Meta saying the app uses VNC. (inference) A continuous VNC picture of a Linux display is the
kind of stream in which the page animates and a pointer can travel. A poll of JPEGs after each
action is not.

## 3. How products get a visible, moving mouse

Headless Chrome does not draw a pointer for synthetic input. `Input.dispatchMouseEvent` delivers
the event at x, y. The cursor glyph is not part of the page, so it is absent from screenshots
and from a screencast unless something else paints it. Products that show a traveling mouse do
two separate jobs: stream frames continuously, and put a pointer in those frames.

**Stream.** Two patterns cover the demos that look like a real browser:

- **A virtual desktop, streamed.** Chromium runs on Xvfb (or a real window on a VM). x11vnc or a
  similar server sends the framebuffer over VNC, often into the page with noVNC. WebRTC is the
  same idea with a different transport. Navigation, scrolling, and CSS animation are in the
  video because the display is being recorded, not photographed after each action. If the agent
  moves the real X pointer (`xdotool` and the like), that cursor is in the pixels.
- **CDP screencast of the page.** `Page.startScreencast` emits JPEG (or PNG) frames as the page
  changes, over the DevTools socket. The viewer paints them on a canvas. Damage-driven: a quiet
  page sends almost nothing. This needs no X server. Playwright's `page.screenshot` is the
  one-shot cousin of this, not the stream. Playwright has since added cursor animation between
  action points inside its own screencast (commit `83ef991`, May 2026, unverified against a
  Gandalf dependency). Gandalf does not use that path.

**Pointer.** Because the CDP event does not paint one, the usual choices are:

- Move the operating-system pointer on a headed or virtual display, and let the screen capture
  include it. This is what a VNC desktop shows, and what the Muse Mac app shows via Accessibility.
- Draw a fake cursor. A `pointer-events: none` element in a closed shadow root, or a cursor
  painted on the viewer canvas from the coordinates of each action. Click ripples are the same
  idea. Chrome's `Page.setInputVisualization` (Puppeteer's `Browser.visualizeInput()`, recent
  Chrome) asks Chrome itself to draw a click marker into screenshots and screencasts without
  touching the DOM. A DOM overlay has to be re-injected after every navigation, and it has to
  be hidden before the model's own screenshot or the model starts clicking the cursor.

A write-up that states the constraint directly: headless_use's viewer docs say that on headless
Linux there is no OS cursor for `Input.dispatchMouseEvent`, so the viewer injects an overlay and
streams `Page.startScreencast` as MJPEG. Threadknot's browser notes say the same and animate the
overlay along a path while dispatching real CDP moves less often. (Both unverified as Muse's
method. They are the standard technique.)

**Which of these matches "I can see the mouse move and the page navigate."** The continuous
stream plus a pointer. Meta's published design (a full Chromium on a Linux VM, a viewing window,
takeover) fits a virtual-display stream. The useapi noVNC client is the public artifact that
matches that fit. A screencast plus a drawn cursor produces the same experience and is the
approach that fits Gandalf's existing headless Playwright browser. Meta has not said which one
Muse uses.

## 4. Could Gandalf do the same?

(inference) Yes, on the browser he already runs. Open a CDP session on the Playwright page
(`page.context().new_cdp_session`), call `Page.startScreencast`, and push each JPEG to the live
panel over a websocket or as a canvas stream. Draw a cursor on the viewer (or inject one) and
move it toward the element before the click, because this headless Chromium will not paint a
pointer. Polling `page.screenshot` faster would still be a slide of stills, and still cursorless.

What stays hard:

- Chrome stops sending screencast frames unless each one is acked (`Page.screencastFrameAck`).
- A cursor injected into the page disappears on navigation and has to be put back. A cursor
  drawn only in the viewer does not have that problem, but then Gandalf has to know the
  coordinates. Today's `locator.click()` jumps to the element and reports no path.
- The model's screenshots and the page text he reads must not include the fake cursor. Hide it
  before `shot()`, and keep it out of the accessibility tree.
- The panel image is scaled to the window. Clicks already map by fraction of width and height,
  which still works if the stream uses the same viewport.
- Bandwidth. A quiet page is cheap with a damage-driven screencast. A page that animates is
  roughly a screen share. The current poll is one small JPEG a second regardless.

A virtual display plus noVNC would also work and would show a real cursor if something moved
the X pointer. It is a larger change: Gandalf's browser is headless Playwright with a persistent
profile, not a VM.

## Sources

Gandalf (this repo, read 2026-12-16):

- `src/gandalf/web/page.html` — the live `<img>`
- `src/gandalf/web/static/live.js` — 900 ms / 350 ms poll, take-over input
- `src/gandalf/web/static/app.js` — `cast` starts the poll; the websocket is chat events
- `src/gandalf/web/app.py` — `GET /view/{app}` screenshots; `POST /view/{app}/act` is the user's hands
- `src/gandalf/native/browser/__init__.py` — `headless=True`, `shot()`
- `src/gandalf/native/browser/click.py` — `found.click()`
- `src/gandalf/native/browser/read.py` — a screenshot saved with the read
- `src/gandalf/web/static/turn.js` — the step thumbnail

Meta, primary:

- Muse product page: https://ai.meta.com/muse/
- How We Built Safety Into Muse: https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse
- How your Muse agent browses the web: https://www.meta.com/help/superintelligence/2124746764949121/
- How Muse works with your Mac: https://www.meta.com/help/superintelligence/1126304576638594/
- Model API, Build a computer-use agent (the screenshot loop, not the consumer viewer): https://dev.meta.ai/docs/computer-use

Third-party, unverified as Meta's implementation:

- Inside Muse's browser stack: https://mouse.dev/blog/muse-browser/
- useapi.net, third-party Muse API: https://useapi.net/docs/api-muse-v1
- useapi.net live browser guide: https://useapi.net/docs/api-muse-v1/live-browser-guide
- useapi.net viewer (noVNC / RFB): https://useapi.net/docs/api-muse-v1/post-muse-chats-chatId-browser-taskId-viewer

How a live view usually gets a cursor (not claims about Muse):

- headless_use viewer (overlay plus `Page.startScreencast`): https://docs.rs/headless-use/latest/headless_use/viewer/index.html
- Threadknot browser notes (no cursor in headless Chrome; overlay): https://github.com/smith-network-solutions/threadknot/blob/master/docs/BROWSER.md
- turno, cursor drawn by Chrome: https://turno.wimo.dev/blog/agent-cursor-drawn-by-chrome
- Puppeteer `Browser.visualizeInput()`: https://github.com/puppeteer/puppeteer/blob/main/docs/api/puppeteer.browser.visualizeinput.md
- Playwright screencast cursor animation: https://github.com/microsoft/playwright/commit/83ef991c9f37cf0007258ed4a92ab9bbed445bd7

// The phone's keyboard lies over the page: the toolbar stays where it is, and the message box sits on top of the keys.
const FIELD = "input, textarea, select, [contenteditable=true]";
const KEYS = 80;  // anything lower is the browser's own bar, not a keyboard

export function keyboard() {
  const root = document.documentElement, body = document.body, view = visualViewport;
  const typing = () => (document.activeElement?.matches(FIELD) ? document.activeElement : null);

  function fit() {
    const covered = view.scale > 1.01 ? 0 : Math.round(body.offsetHeight - view.height);  // pinched in, the view is small with no keyboard
    const open = covered > KEYS, opened = open && !body.classList.contains("keyboard");
    body.classList.toggle("keyboard", open);
    root.style.setProperty("--keyboard", `${open ? covered : 0}px`);
    root.style.setProperty("--pushed", `${open ? Math.round(view.offsetTop) : 0}px`);  // however far the phone still slid the page
    if (open && (scrollY || view.offsetTop)) scrollTo(0, 0);
    if (opened) typing()?.scrollIntoView({ block: "nearest" });  // a field inside the chat is not left under the keys
  }
  view.addEventListener("resize", fit);
  view.addEventListener("scroll", fit);
  fit();

  // An iPhone slides the whole page up to a field as it is focused, but not to one it cannot see.
  addEventListener("focusin", ({ target }) => {
    if (!navigator.maxTouchPoints || !target.matches(FIELD)) return;
    target.style.opacity = 0;
    setTimeout(() => { target.style.opacity = ""; });
  });
  addEventListener("pointerdown", ({ target }) => {  // on a phone, tapping the chat does not blur the field by itself
    const field = typing();
    if (field && !field.contains(target) && !target.closest(`${FIELD}, #slash, #say button`)) field.blur();  // Send must not move from under the finger
  });
}

// The transcript never moves the reader against their will. A new message of theirs takes the top of
// the pane, with room under it for the reply to fill; a button brings them back when they are far from the end.
export function scroller(pane, latest) {
  const gap = () => pane.scrollHeight - pane.scrollTop - pane.clientHeight;
  pane.addEventListener("scroll", () => { latest.hidden = gap() < 160; }, { passive: true });
  latest.onclick = () => pane.scrollTo({ top: pane.scrollHeight, behavior: "smooth" });

  return {
    end() { pane.scrollTop = pane.scrollHeight; latest.hidden = true; },
    anchor(exchange) {
      for (const other of pane.querySelectorAll(".exchange")) other.style.minHeight = "";
      exchange.style.minHeight = `${pane.clientHeight - 32}px`;
      exchange.scrollIntoView({ block: "start", behavior: "smooth" });
    },
    show: node => node.scrollIntoView({ block: "nearest", behavior: "smooth" }),  // a card that needs the user
    near: () => gap() < 160,
  };
}

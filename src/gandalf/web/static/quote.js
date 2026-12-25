// Select part of an answer and a button offers to quote it in the next message.
import { dismiss, el, icon } from "./dom.js";

export function quoting(onQuote) {
  const offer = Object.assign(el("button", "quote"), { type: "button", hidden: true });
  offer.append(icon("retry"), "Quote");
  document.body.append(offer);
  document.addEventListener("selectionchange", () => {
    const chosen = getSelection(), inside = chosen.toString().trim() && chosen.anchorNode?.parentElement?.closest(".msg.gandalf .md");
    offer.hidden = !inside;
    if (!inside) return;
    const box = chosen.getRangeAt(0).getBoundingClientRect();
    Object.assign(offer.style, { left: `${box.left + box.width / 2}px`, top: `${box.top}px` });
  });
  offer.onmousedown = press => {  // before the click can clear what is selected
    press.preventDefault();
    onQuote(getSelection().toString().trim());
    getSelection().removeAllRanges();
  };
  dismiss(() => { offer.hidden = true; getSelection().removeAllRanges(); }, target => offer.contains(target) || Boolean(getSelection().anchorNode?.parentElement?.closest(".msg.gandalf .md")?.contains(target)));
}

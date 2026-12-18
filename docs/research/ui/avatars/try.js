// Demo only: the demo server adds this to the app's page. It wears the avatar and the colour picked on the board,
// so both can be judged where they would live. The page's own orbs stay, hidden; a drawn avatar stands after
// each one and follows it.
import { ACCENTS, wear } from "./accents.js";
import { ORBS, STYLES, avatar } from "./avatar.js";

const root = document.documentElement, $ = query => document.querySelector(query);
const el = (tag, props, ...kids) => { const node = Object.assign(document.createElement(tag), props); node.append(...kids); return node; };

function stand(pic, state, size) {  // the drawn avatar after one of the page's orbs: made once, then found again
  if (!pic || !root.dataset.avatar) return;
  if (!pic.nextElementSibling?.matches(".av")) pic.after(avatar(root.dataset.avatar, state, size));
  return pic.nextElementSibling;
}
function follow() {  // the top bar's avatar takes its state from the orb the page keeps changing
  const pic = $("#mood"), node = stand(pic, "idle");
  if (!node) return;
  node.hidden = pic.hidden;
  node.dataset.state = pic.dataset.state || "idle";
  node.classList.toggle("small", node.dataset.state === "idle");  // at rest he is small in the bar, and drawn for that size
}
function dress(style = root.dataset.avatar ?? "") {
  for (const old of document.querySelectorAll(".brand .av, .bar .av, .welcome .av")) old.remove();
  if (style) localStorage.setItem("avatar", root.dataset.avatar = style);
  else { delete root.dataset.avatar; localStorage.removeItem("avatar"); }
  stand($(".brand gandalf-orb"), "still", 26);
  stand($(".welcome .portrait"), "idle");
  follow();
}
function pick(label, options, value, change) {
  const select = el("select", { ariaLabel: label, onchange: () => change(select.value) }, ...options.map(([id, name]) => new Option(name, id)));
  select.value = value;
  return select;
}

wear(localStorage.getItem("accent"));
dress();
new MutationObserver(follow).observe($("#mood"), { attributes: true, attributeFilter: ["data-state", "hidden"] });
new MutationObserver(() => stand($(".welcome .portrait"), "idle")).observe($("#talk"), { childList: true });
document.body.append(el("details", { className: "try" }, el("summary", { title: "Try an avatar and a colour" }, "✦"), el("div", {},
  pick("Avatar", [["", "The app's own"], ...STYLES.map(({ id, name }, index) => [id, `${index + 1} · ${name}`]),
    ...ORBS.map(({ id, name }, index) => [id, `Orb ${index + 1} · ${name}`])], root.dataset.avatar ?? "", dress),
  pick("Colour", Object.entries(ACCENTS).map(([id, { name }]) => [id, name]), root.dataset.accent, id => { wear(id); localStorage.setItem("accent", id); }),
  el("a", { href: "/designs/" }, "See them all"))));

// A personal link carries its key after the #, where no server log sees it. Trade it for a cookie
// the page's scripts cannot read, drop the key from the address bar, and load the chat it opens.
async function enter() {
  if (location.hash.length < 2) return;
  await fetch("/enter", { method: "POST", body: JSON.stringify({ key: location.hash.slice(1) }) });
  history.replaceState(null, "", "/");
  location.reload();
}
addEventListener("hashchange", enter);
await enter();

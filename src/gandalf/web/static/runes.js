// What a cast is called while it happens: an icon and plain words, from the rune's name and its inputs.
// A rune from a connected app has no entry here, so its own name is said with the underscores taken out.
const plain = name => String(name ?? "").replaceAll("_", " ");
const host = url => { try { return new URL(url).hostname.replace(/^www\./, ""); } catch { return url || "a page"; } };

const SAID = {
  "web.search": ["search", i => `Searching the web for “${i.words}”`],
  "web.fetch": ["globe", i => `Reading ${host(i.url)}`],
  "browser.open": ["globe", i => `Opening ${host(i.url)}`],
  "browser.read": ["eye", () => "Reading the page"],
  "browser.scroll": ["down", i => `Scrolling ${i.direction || "the page"}`],
  "browser.screenshot": ["eye", () => "Taking a screenshot"],
  "browser.click": ["cursor", i => `Clicking ${i.target}`],
  "browser.type": ["keyboard", i => `Typing into ${i.target}`],
  "files.read": ["file", i => `Reading ${i.path}`],
  "files.list": ["file", i => `Looking in ${i.path || "the workspace"}`],
  "files.search": ["search", i => `Searching the files for “${i.text || i.name}”`],
  "files.write": ["pencil", i => `Writing ${i.path}`],
  "files.edit": ["pencil", i => `Editing ${i.path}`],
  "files.move": ["file", i => `Moving ${i.path}`],
  "files.delete": ["trash", i => `Deleting ${i.path}`],
  "shell.run": ["terminal", i => `Running ${i.command}`],
  "shell.run_code": ["terminal", () => "Running Python"],
  "shell.install": ["download", i => `Installing ${i.packages}`],
  "chronicle.remember": ["memory", i => `Remembering in the ${i.scroll || "user"} scroll`],
  "chronicle.recall": ["memory", i => `Reading the ${i.scroll} scroll`],
  "chronicle.search": ["memory", i => `Searching the Chronicle for “${i.words}”`],
  "chronicle.forget": ["memory", i => `Forgetting from the ${i.scroll} scroll`],
  "chronicle.confirm": ["memory", () => "Confirming a memory"],
  "fires.list": ["flame", () => "Checking the Signal Fires"],
  "fires.light": ["flame", i => `Lighting ${plain(i.name)}`],
  "fires.douse": ["flame", i => `Putting out ${plain(i.name)}`],
  "grimoire.list_runes": ["book", () => "Reading the Grimoire"],
  "grimoire.list_spells": ["book", () => "Looking through the spells"],
  "grimoire.cast_spell": ["wand", i => `Casting /${i.name}`],
  "grimoire.save_spell": ["wand", i => `Saving the spell /${i.name}`],
  "mithril.seek": ["link", i => `Looking for a thread to ${i.word}`],
  "mithril.connect": ["link", i => `Connecting ${i.name}`],
  "mithril.cut": ["link", i => `Cutting the thread to ${i.name}`],
  "user.ask": ["question", i => `Asking you: ${i.question}`],
  "user.notify": ["bell", () => "Telling you"],
  "record.read": ["scroll", () => "Reading the Record"],
  "outlook.connect": ["mail", () => "Connecting Outlook"],
  "outlook.inbox": ["mail", () => "Checking the inbox"],
  "outlook.read_message": ["mail", () => "Reading a message"],
  "outlook.draft": ["mail", i => `Drafting a message to ${i.to}`],
  "outlook.send": ["mail", i => `Sending a message to ${i.to}`],
};

export function describe(rune, inputs = {}) {
  const [app, ...name] = rune.split(".");
  const [icon, words] = SAID[rune] || ["rune", () => `${app}: ${plain(name.join("."))}`];
  return { icon, text: words(inputs || {}) };
}

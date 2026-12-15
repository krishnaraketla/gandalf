// Renaming a chat: click its title, type, Enter keeps it, Escape does not.
export function renaming(heading, keep) {
  heading.addEventListener("keydown", key => { if (key.key === "Enter" && !heading.isContentEditable) heading.click(); });
  heading.onclick = () => {
    if (!heading.classList.contains("renamable") || heading.isContentEditable) return;
    const before = heading.textContent;
    heading.contentEditable = "true";
    getSelection().selectAllChildren(heading);
    heading.onkeydown = key => {
      if (key.key === "Enter") { key.preventDefault(); heading.blur(); }
      if (key.key === "Escape") { key.stopPropagation(); heading.textContent = before; heading.blur(); }
    };
    heading.onblur = () => {
      heading.contentEditable = "false";
      const now = heading.textContent.trim();
      keep(now && now !== before ? now : before, Boolean(now) && now !== before);
    };
  };
}

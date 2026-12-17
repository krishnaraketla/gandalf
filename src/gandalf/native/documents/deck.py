import re
from typing import Annotated

from pptx import Presentation
from pptx.util import Inches, Pt

from .. import Kit, rune
from ..files import fresh, made, place

PICTURE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")


def slides_of(text: str) -> list[dict]:
    """Each slide: its title, its points as (depth, words), its pictures and its speaker notes."""
    every = []
    for part in re.split(r"(?m)^\s*---\s*$", text):
        slide = {"title": "", "points": [], "pictures": [], "notes": []}
        notes = False
        for line in part.splitlines():
            if not line.strip():
                continue
            if notes:
                slide["notes"].append(line.strip())
            elif line.lstrip().startswith("#") and not slide["title"]:
                slide["title"] = line.lstrip("# ").strip()
            elif line.strip().lower().startswith("notes:"):
                notes = True
                slide["notes"].append(line.strip()[6:].strip())
            elif found := PICTURE.search(line):
                slide["pictures"].append(found[1])
            else:
                depth = (len(line) - len(line.lstrip())) // 2
                slide["points"].append((min(depth, 4), re.sub(r"^\s*([-*]|\d+\.)\s+", "", line).strip()))
        if slide["title"] or slide["points"] or slide["pictures"]:
            every.append(slide)
    return every


@rune("write")
async def deck(kit: Kit, slides: Annotated[str, "the slides, separated by lines of ---. In each: a # title line, then points as - lines (indent two spaces to nest), "
                                                "a picture from your workspace as ![what](images/x.png), and speaker notes after a Notes: line. The first slide is the title slide"],
               path: Annotated[str, "where to keep it in your workspace, such as decks/plan.pptx; empty for a new name"]) -> str:
    """Make a slide deck as a PowerPoint file (.pptx), which Keynote and Google Slides also open. Kept in your workspace."""
    found = slides_of(slides)
    if not found:
        raise ValueError("there are no slides in what was given")
    where, show = fresh(kit, path, "decks", ".pptx"), Presentation()
    for number, slide in enumerate(found):
        page = show.slides.add_slide(show.slide_layouts[0 if number == 0 else 5 if slide["pictures"] else 1])
        page.shapes.title.text = slide["title"]
        if number == 0:
            page.placeholders[1].text = "\n".join(words for _, words in slide["points"])
        elif slide["pictures"]:
            pictures = [file for picture in slide["pictures"][:2] if (file := place(kit, picture)).is_file()]
            for at, file in enumerate(pictures):  # one picture as tall as fits; two side by side
                size = {"height": Inches(5.2)} if len(pictures) == 1 else {"width": Inches(4.4)}
                page.shapes.add_picture(str(file), Inches(0.8 + at * 4.6), Inches(1.7), **size)
        else:
            body = page.placeholders[1].text_frame
            body.clear()
            for at, (depth, words) in enumerate(slide["points"]):
                line = body.paragraphs[0] if at == 0 else body.add_paragraph()
                line.text, line.level = words, depth
                line.font.size = Pt(24 - 3 * depth)
        if slide["notes"]:
            page.notes_slide.notes_text_frame.text = "\n".join(slide["notes"])
    show.save(where)
    return f"Made a deck of {len(found)} slides {made(kit, where)}"

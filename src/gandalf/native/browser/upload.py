from typing import Annotated

from .. import Kit, rune
from ..files import place, shown
from . import locate, page, watching


@rune("asks")  # the card names the file and the page it goes to
async def upload(kit: Kit, target: Annotated[str, "the file field, or the button that opens the file picker: its words, label, or a CSS selector"],
                 path: Annotated[str, "the file in your workspace to upload, such as reports/march.pdf"]) -> str:
    """Upload a file from your workspace on the open page."""
    at, file = await page(kit), place(kit, path)
    if stopped := watching(kit):
        return stopped
    if not file.is_file():
        raise ValueError(f"there is no file {path} in the workspace")
    found, _ = await locate(at, target)
    if await found.evaluate("node => node.tagName === 'INPUT' && node.type === 'file'"):
        await found.set_input_files(file)
    else:  # a button that opens the picker: the picker is answered with the file
        async with at.expect_file_chooser() as picker:
            await found.click()
        await (await picker.value).set_files(file)
    kit.home.record.note("browser_upload", url=at.url, file=shown(kit, file))
    return f"Uploaded {shown(kit, file)} on {at.url}."

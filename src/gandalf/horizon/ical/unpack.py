"""The calendars in a file: an .ics, or the .zip of them Google gives."""

from io import BytesIO
from zipfile import BadZipFile, ZipFile

from icalendar import Calendar

MOST = 30_000_000  # the most bytes of calendar that are read
WANTED = "this is not a calendar file: export it as iCalendar (.ics), or give the .zip Google makes"


def calendars(data: bytes) -> list[Calendar]:
    try:
        found = [calendar for text in texts(data) for calendar in Calendar.from_ical(text, multiple=True)]
    except (ValueError, BadZipFile):
        found = []
    if not found:
        raise ValueError(WANTED)
    return found


def texts(data: bytes) -> list[bytes]:
    if not data.startswith(b"PK"):
        return [data]
    with ZipFile(BytesIO(data)) as folder:
        inside = [file for file in folder.infolist() if file.filename.endswith(".ics") and not file.filename.startswith("__MACOSX")]
        return [folder.read(file) for file in inside] if sum(file.file_size for file in inside) <= MOST else []

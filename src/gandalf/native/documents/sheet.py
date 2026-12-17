import csv
import io
import re
from typing import Annotated

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from .. import Kit, rune
from ..files import fresh, made


def value(cell: str):
    """A number as a number, a formula (=SUM(B2:B9)) as a formula, anything else as text."""
    text = cell.strip()
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    if re.fullmatch(r"-?\d*\.\d+|-?\d+\.\d*", text):
        return float(text)
    return text


@rune("write")
async def sheet(kit: Kit, tables: Annotated[str, "the rows as CSV, the first row the headings. For more than one sheet, start each with a line ## Sheet name. "
                                                "A cell may be a formula, such as =SUM(B2:B9)"],
                path: Annotated[str, "where to keep it in your workspace, such as budgets/2027.xlsx; empty for a new name"]) -> str:
    """Make a spreadsheet as an Excel file (.xlsx), which Numbers and Google Sheets also open: headings in bold,
    columns sized to fit, the heading row kept in view. Kept in your workspace."""
    parts = re.split(r"(?m)^##\s*(.+?)\s*$", tables.strip())
    named = [("Sheet1", parts[0])] if parts[0].strip() else []
    named += [(parts[at][:31], parts[at + 1]) for at in range(1, len(parts) - 1, 2)]
    if not named:
        raise ValueError("there are no rows in what was given")
    where, book = fresh(kit, path, "sheets", ".xlsx"), Workbook()
    book.remove(book.active)
    counted = []
    for name, rows in named:
        page = book.create_sheet(re.sub(r"[\[\]:*?/\\]", " ", name) or "Sheet")
        for row in csv.reader(io.StringIO(rows.strip())):
            page.append([value(cell) for cell in row])
        for cell in page[1]:
            cell.font = Font(bold=True)
        page.freeze_panes = "A2"
        for column in page.columns:
            page.column_dimensions[get_column_letter(column[0].column)].width = min(60, 2 + max(len(str(cell.value or "")) for cell in column))
        counted.append(f"{page.title} ({page.max_row} rows)")
    book.save(where)
    return f"Made a spreadsheet with {', '.join(counted)} {made(kit, where)}"

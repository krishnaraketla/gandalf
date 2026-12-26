"""Calendar files (.ics, iCalendar), the format Google, Apple and Outlook all export and import."""

from .read import read, told
from .take import take
from .write import write

__all__ = ["read", "take", "told", "write"]

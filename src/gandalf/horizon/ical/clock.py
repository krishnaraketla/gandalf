"""Time zones: what the clock says here, or there."""

import os
import re
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo


def wall(at: date, zone: str = "") -> str:
    """What the clock says then, in the zone or here. A whole day, or a time with no zone of its own, is taken as it is."""
    return str(at.astimezone(ZoneInfo(zone) if zone else None) if getattr(at, "tzinfo", None) else at)[:16]


def elsewhere(start: datetime) -> str:
    """The time zone it is in, when the clock there is not the clock here all year."""
    zone, now = getattr(start.tzinfo, "key", "") or ("UTC" if start.tzinfo is UTC else ""), datetime.now(UTC)
    year = [now + timedelta(days=30 * month) for month in range(13)] if zone else []
    return zone if any(wall(at, zone) != wall(at) for at in year) else ""


def home_zone() -> str:
    """The name of the time zone here, or nothing when this machine does not say."""
    found = re.search(r"zoneinfo[^/]*/(.+)", os.path.realpath("/etc/localtime"))
    try:
        return ZoneInfo(os.environ.get("TZ") or found[1]).key
    except (ValueError, KeyError, TypeError):
        return ""

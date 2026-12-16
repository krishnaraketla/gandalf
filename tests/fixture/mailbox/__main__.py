"""python -m tests.fixture.mailbox [locked]   (MCP on stdio; locked: refuses to start without its key)"""

import os
import sys

from .server import KEY, build

if "locked" in sys.argv and os.environ.get("MAILBOX_KEY") != KEY:
    sys.exit("the mailbox is locked")
build().run("stdio")

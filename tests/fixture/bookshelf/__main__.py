"""python -m tests.fixture.bookshelf [layout] [port] [locked]"""

import sys
import time

from .server import serve

layout, port = (int(arg) for arg in (sys.argv[1:] + ["1", "8000"])[:2])
with serve(layout, port, locked="locked" in sys.argv) as url:
    print(f"Bookshelf layout {layout} at {url}  (Ctrl+C to stop)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass

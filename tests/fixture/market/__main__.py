"""python -m tests.fixture.market [port]"""

import sys
import time

from .server import serve

port = int((sys.argv[1:] + ["8020"])[0])
with serve(port) as url:
    print(f"Mirkwood Market at {url}  (Ctrl+C to stop)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass

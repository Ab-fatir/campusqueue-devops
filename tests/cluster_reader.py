"""A timed in-cluster probe that validates each listing and reports latency."""
import concurrent.futures
import sys
import time
import urllib.request

workers, seconds = map(int, sys.argv[1:])
start = time.monotonic()

def read(i):
    time.sleep(i * .3)
    while time.monotonic() - start < seconds:
        t = time.monotonic()
        try:
            with urllib.request.urlopen('http://web:8000/', timeout=5) as response:
                page = response.read()
            status = "error" if b"Recent tickets" not in page else (
                "v2" if b"HELP DESK / v2" in page else "v1")
        except Exception:
            status = "error"
        print(f"{time.time():.3f},{status},{(time.monotonic()-t)*1000:.1f}",flush=True)
        time.sleep(.1)

with concurrent.futures.ThreadPoolExecutor(workers) as pool:
    list(pool.map(read, range(workers)))

"""Show the live log of a running Kaggle kernel:  python kaggle/klog.py <kernel-slug> [seconds] [tail-chars]"""
import sys, threading, time
from kaggle.api.kaggle_api_extended import KaggleApi

slug = sys.argv[1] if "/" in sys.argv[1] else "nasiruddin1310/" + sys.argv[1]
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 25
tail = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
api = KaggleApi(); api.authenticate()
buf = []


def pull():
    try:
        for ev in api.kernels_logs_stream(slug):
            buf.append(ev.get("data", ""))
    except Exception as e:  # noqa: BLE001
        buf.append(f"\n[stream ended: {e!r}]")


th = threading.Thread(target=pull, daemon=True)
th.start()
th.join(secs)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
print("".join(buf)[-tail:])

#!/usr/bin/env bash
# Overwrite the code parts (secpipe/, specs/, tests/, labpc/) of ~/RTL_SecAudit from a newer bundle zip.
# Usage: bash /mnt/e/RTL_SecAudit/update.sh /mnt/e/RTL_SecAudit/<bundle>.zip
set -euo pipefail
ZIP="$1"; WORK=~/RTL_SecAudit
python3 - "$ZIP" "$WORK" <<'EOF'
import sys, zipfile, pathlib
z = zipfile.ZipFile(sys.argv[1]); out = pathlib.Path(sys.argv[2]); n = 0
for name in z.namelist():
    rel = name.split("/", 1)[1] if "/" in name else name
    if rel.split("/")[0] in ("secpipe", "specs", "tests", "labpc") and not name.endswith("/"):
        p = out / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(z.read(name)); n += 1
print("updated files:", n)
EOF
echo "[$(date '+%F %T')] code updated from $ZIP" >> /mnt/e/RTL_SecAudit/results/lab.log

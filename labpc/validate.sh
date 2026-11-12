#!/usr/bin/env bash
source /home/nasir/oss-cad-suite/environment
export PATH=~/RTL_SecAudit/.venv/bin:$PATH SECPIPE_YOSYS=/home/nasir/oss-cad-suite/bin/yosys
cd ~/RTL_SecAudit && time python -m secpipe validate 2>&1 | tail -40

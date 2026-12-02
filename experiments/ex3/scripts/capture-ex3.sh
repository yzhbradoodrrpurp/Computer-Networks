#!/bin/bash
set -euo pipefail
EX3_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EX3_OWNER="${SUDO_USER:-$(id -un)}"
EX3_STAMP="$(date +%Y%m%d-%H%M%S)"
EX3_CAP="$EX3_ROOT/evidence/ex3-$EX3_STAMP.pcapng"
EX3_LOG="$EX3_ROOT/evidence/capture-$EX3_STAMP.log"
if [ "$(id -u)" != 0 ]; then echo '请使用 sudo 运行本脚本'; exit 1; fi
printf '%s\n' "$EX3_CAP" > "$EX3_ROOT/evidence/current-capture.txt"
touch "$EX3_CAP" "$EX3_LOG"
chown "$EX3_OWNER" "$EX3_CAP" "$EX3_LOG" "$EX3_ROOT/evidence/current-capture.txt"
echo "正在抓取 en0：$EX3_CAP"
echo '仅捕获 gaia 实验服务器 TCP 流量与 UDP 53 端口；最长10分钟，Ctrl+C可提前保存。'
/Applications/Wireshark.app/Contents/MacOS/dumpcap -i en0 -f '(host gaia.cs.umass.edu and tcp) or (udp port 53)' -a duration:600 -w "$EX3_CAP" 2>&1 | tee "$EX3_LOG"

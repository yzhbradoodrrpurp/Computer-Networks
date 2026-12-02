#!/bin/bash
set -euo pipefail
EX4_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EX4_OWNER="${SUDO_USER:-$(id -un)}"
EX4_STAMP="$(date +%Y%m%d-%H%M%S)"
EX4_OUT="$EX4_ROOT/evidence/run-$EX4_STAMP"
EX4_TARGET=202.115.32.43
EX4_CAPTURE_PID=''
if [ "$(id -u)" != 0 ]; then echo '请使用 sudo 运行本脚本'; exit 1; fi
mkdir -p "$EX4_OUT"
printf '%s\n' "$EX4_OUT" > "$EX4_ROOT/evidence/current-run.txt"
chown "$EX4_OWNER" "$EX4_OUT" "$EX4_ROOT/evidence/current-run.txt"
cleanup() {
  if [ -n "$EX4_CAPTURE_PID" ] && kill -0 "$EX4_CAPTURE_PID" 2>/dev/null; then
    kill -INT "$EX4_CAPTURE_PID" 2>/dev/null || true
    wait "$EX4_CAPTURE_PID" 2>/dev/null || true
  fi
  chown -R "$EX4_OWNER" "$EX4_OUT"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
start_capture() {
  local name="$1"
  touch "$EX4_OUT/$name.pcapng" "$EX4_OUT/$name-capture.log"
  chown "$EX4_OWNER" "$EX4_OUT/$name.pcapng" "$EX4_OUT/$name-capture.log"
  /Applications/Wireshark.app/Contents/MacOS/dumpcap -i en0 -f 'ip proto 1' -a duration:240 -w "$EX4_OUT/$name.pcapng" > "$EX4_OUT/$name-capture.log" 2>&1 &
  EX4_CAPTURE_PID=$!
  sleep 1
  if ! kill -0 "$EX4_CAPTURE_PID" 2>/dev/null; then cat "$EX4_OUT/$name-capture.log"; exit 1; fi
  echo "正在抓取 ${name}：$EX4_OUT/$name.pcapng"
}
stop_capture() {
  kill -INT "$EX4_CAPTURE_PID" 2>/dev/null || true
  wait "$EX4_CAPTURE_PID" 2>/dev/null || true
  EX4_CAPTURE_PID=''
}
{
  date '+%Y-%m-%d %H:%M:%S %z'
  /usr/bin/sw_vers
  /sbin/route -n get "$EX4_TARGET"
  /sbin/ifconfig en0
  /usr/bin/dig cs.scu.edu.cn A
  /Applications/Wireshark.app/Contents/MacOS/dumpcap --version
} > "$EX4_OUT/environment.txt" 2>&1
start_capture task1-ping
printf '$ /sbin/ping -n -c 5 -s 32 -W 1500 %s\n' "$EX4_TARGET" | tee "$EX4_OUT/task1-ping.txt"
/sbin/ping -n -c 5 -s 32 -W 1500 "$EX4_TARGET" 2>&1 | tee -a "$EX4_OUT/task1-ping.txt" || true
sleep 1
stop_capture
start_capture task2-large
printf '$ /sbin/ping -n -c 5 -s 2500 -W 1500 %s\n' "$EX4_TARGET" | tee "$EX4_OUT/task2-large.txt"
/sbin/ping -n -c 5 -s 2500 -W 1500 "$EX4_TARGET" 2>&1 | tee -a "$EX4_OUT/task2-large.txt" || true
sleep 1
stop_capture
start_capture task2-ttl
for EX4_TTL in 2 1 $(seq 3 30); do
  EX4_FILE="$EX4_OUT/ttl-$EX4_TTL.txt"
  printf '$ /sbin/ping -n -c 5 -s 32 -m %s -W 1000 %s\n' "$EX4_TTL" "$EX4_TARGET" | tee "$EX4_FILE"
  /sbin/ping -n -c 5 -s 32 -m "$EX4_TTL" -W 1000 "$EX4_TARGET" 2>&1 | tee -a "$EX4_FILE" || true
  if [ "$EX4_TTL" -ge 3 ] && /usr/bin/grep -q "bytes from $EX4_TARGET:" "$EX4_FILE"; then break; fi
done
sleep 1
stop_capture
start_capture task3-traceroute
printf '$ /usr/sbin/traceroute -I -n -m 30 -q 3 -w 1 %s\n' "$EX4_TARGET" | tee "$EX4_OUT/task3-traceroute.txt"
/usr/sbin/traceroute -I -n -m 30 -q 3 -w 1 "$EX4_TARGET" 2>&1 | tee -a "$EX4_OUT/task3-traceroute.txt" || true
sleep 1
stop_capture
cleanup
printf '\n真实抓包已完成。结果目录：%s\n' "$EX4_OUT"

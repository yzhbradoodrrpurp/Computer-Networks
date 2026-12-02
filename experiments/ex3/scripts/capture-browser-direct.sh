#!/bin/bash
set -euo pipefail
EX3_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EX3_OWNER="${SUDO_USER:-$(id -un)}"
EX3_STAMP="$(date +%Y%m%d-%H%M%S)"
EX3_CAP="$EX3_ROOT/evidence/browser-$EX3_STAMP.pcapng"
EX3_OLD="$EX3_ROOT/evidence/proxy-bypass-$EX3_STAMP.txt"
if [ "$(id -u)" != 0 ]; then echo '请使用 sudo 运行本脚本'; exit 1; fi
/usr/sbin/networksetup -getproxybypassdomains Wi-Fi > "$EX3_OLD"
EX3_DOMAINS=()
while IFS= read -r EX3_LINE; do
  [ -z "$EX3_LINE" ] || EX3_DOMAINS+=("$EX3_LINE")
done < "$EX3_OLD"
restore_proxy() {
  /usr/sbin/networksetup -setproxybypassdomains Wi-Fi "${EX3_DOMAINS[@]}"
  echo '已恢复原来的代理例外列表。'
}
trap restore_proxy EXIT
/usr/sbin/networksetup -setproxybypassdomains Wi-Fi "${EX3_DOMAINS[@]}" gaia.cs.umass.edu
touch "$EX3_CAP"
chown "$EX3_OWNER" "$EX3_CAP" "$EX3_OLD"
printf '%s\n' "$EX3_CAP" > "$EX3_ROOT/evidence/current-browser-capture.txt"
chown "$EX3_OWNER" "$EX3_ROOT/evidence/current-browser-capture.txt"
echo '已临时让 gaia.cs.umass.edu 绕过代理；其他站点保持原来的代理设置。'
echo "正在抓取 en0：$EX3_CAP"
echo '10分钟后自动停止并恢复代理例外列表；Ctrl+C也会恢复。'
/Applications/Wireshark.app/Contents/MacOS/dumpcap -i en0 -f 'host gaia.cs.umass.edu and tcp' -a duration:600 -w "$EX3_CAP"

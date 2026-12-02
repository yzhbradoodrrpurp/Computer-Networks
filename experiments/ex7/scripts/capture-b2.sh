#!/bin/bash
set -euo pipefail

iface=en0
dumpcap=/Applications/Wireshark.app/Contents/MacOS/dumpcap
[[ "$EUID" -eq 0 && -n "${SUDO_UID:-}" ]] || { echo '请通过 sudo 运行。'; exit 1; }
[[ "$(/sbin/route -n get default | awk '/interface:/ {print $2; exit}')" == "$iface" ]] || { echo '当前默认网卡不是 en0。'; exit 1; }
/usr/sbin/ipconfig getpacket "$iface" >/dev/null 2>&1 || { echo 'en0 没有有效的 DHCP 租约。'; exit 1; }
out="$(cd "$(dirname "$0")/../evidence" && pwd)/B2-$(date +%Y%m%d-%H%M%S)"
mkdir "$out"
trap 'chown -R "$SUDO_UID:$SUDO_GID" "$out"' EXIT
exec > >(tee "$out/commands.txt") 2>&1

echo '续租前的 en0 租约'
date '+%Y-%m-%d %H:%M:%S %z'
/usr/sbin/ipconfig getifaddr "$iface"
/usr/sbin/ipconfig getpacket "$iface"
"$dumpcap" -q -i "$iface" -f 'udp and (port 67 or port 68)' -a duration:60 -w "$out/dhcp.pcapng" &
capture=$!
sleep 2
kill -0 "$capture"
echo '现在点击 系统设置 → Wi-Fi → 详细信息 → TCP/IP → 续租 DHCP 租约。请保持 Wi-Fi 连接。'
wait "$capture"
echo '续租后的 en0 租约'
date '+%Y-%m-%d %H:%M:%S %z'
/usr/sbin/ipconfig getifaddr "$iface"
/usr/sbin/ipconfig getpacket "$iface"
echo "B2 抓包完成：$out"

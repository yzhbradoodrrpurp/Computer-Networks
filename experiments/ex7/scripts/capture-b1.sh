#!/bin/bash
set -euo pipefail
iface=en0
out="$(cd "$(dirname "$0")/../evidence" && pwd)/B1-$(date +%Y%m%d-%H%M%S)"
dumpcap=/Applications/Wireshark.app/Contents/MacOS/dumpcap
[[ "$EUID" -eq 0 && -n "${SUDO_UID:-}" ]] || { echo '请通过 sudo 运行。'; exit 1; }
[[ "$(/sbin/route -n get default | awk '/interface:/ {print $2; exit}')" == "$iface" ]] || { echo '当前默认网卡不是 en0，未修改网络。'; exit 1; }
/usr/sbin/ipconfig getpacket "$iface" >/dev/null 2>&1 || { echo 'en0 没有可读取的 DHCP 租约，未修改网络。'; exit 1; }
mkdir "$out"
chown "$SUDO_UID:$SUDO_GID" "$out"
exec > >(tee "$out/commands.txt") 2>&1
restore=0
trap 'if [[ "$restore" == 1 ]]; then /usr/sbin/ipconfig set "$iface" DHCP || true; fi; chown -R "$SUDO_UID:$SUDO_GID" "$out"' EXIT
set -x
/usr/sbin/ipconfig getpacket "$iface"
"$dumpcap" -q -i "$iface" -f 'udp and (port 67 or port 68)' -a duration:38 -w "$out/dhcp.pcapng" &
capture=$!
sleep 2
kill -0 "$capture"
restore=1
/usr/sbin/ipconfig set "$iface" NONE
sleep 2
/usr/sbin/ipconfig set "$iface" DHCP
for ((attempt=0; attempt<25; attempt++)); do
    if /usr/sbin/ipconfig getifaddr "$iface" && /usr/sbin/ipconfig getpacket "$iface"; then
        restore=0
        break
    fi
    sleep 1
done
/sbin/ifconfig "$iface" | awk '/inet / {print}'
/sbin/route -n get default | awk '/gateway:|interface:/ {print}'
/usr/sbin/scutil --dns | awk '/nameserver\[/ {print}' | sort -u
wait "$capture"
set +x
[[ "$restore" == 0 ]] || { echo '未及时获得 IPv4，退出时将再次尝试启用 DHCP。'; exit 1; }
echo "B1 抓包完成：$out"

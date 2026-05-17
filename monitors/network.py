"""Сетевая статистика и пинг"""

import subprocess
import re
import psutil


def get_network_stats():
    net = psutil.net_io_counters()
    return {
        "sent_mb": round(net.bytes_sent / (1024**2), 1),
        "recv_mb": round(net.bytes_recv / (1024**2), 1),
        "packets_sent": net.packets_sent,
        "packets_recv": net.packets_recv,
    }


def ping_hosts():
    hosts = [
        {"label": "Google DNS", "ip": "8.8.8.8"},
        {"label": "Cloudflare", "ip": "1.1.1.1"},
    ]
    results = []
    for host in hosts:
        try:
            output = subprocess.check_output(
                f"ping -c 2 -W 1 {host['ip']}",
                shell=True,
                text=True,
                timeout=3,
            )
            match = re.search(r"rtt min/avg/max/mdev = [\d.]+/([\d.]+)/", output)
            ping_ms = round(float(match.group(1)), 1) if match else None
        except Exception:
            ping_ms = None
        results.append({**host, "ping_ms": ping_ms})
    return results

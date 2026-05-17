"""Топ процессов по CPU"""

import psutil


def get_top_processes(limit=20):
    processes = []
    for proc in sorted(
        psutil.process_iter(
            ["pid", "name", "cpu_percent", "memory_percent", "memory_info"]
        ),
        key=lambda p: (p.info.get("cpu_percent") or 0),
        reverse=True,
    )[:limit]:
        try:
            info = proc.info
            processes.append(
                {
                    "pid": info["pid"],
                    "name": info["name"],
                    "cpu": round(info["cpu_percent"] or 0, 1),
                    "memory": round(info["memory_percent"] or 0, 1),
                    "rss_mb": (
                        round(info["memory_info"].rss / (1024 * 1024), 1)
                        if info.get("memory_info")
                        else 0
                    ),
                }
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return processes

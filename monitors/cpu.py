"""Сбор статистики процессора(ов)"""

import os
import psutil


def get_cpu_stats():
    """Возвращает полную стату по CPU, включая per-core загрузку"""
    cpu_percent = psutil.cpu_percent(interval=0.5, percpu=True)
    cpu_freq = psutil.cpu_freq()
    load_avg = os.getloadavg()
    cpu_stats = psutil.cpu_stats()

    per_core = [{"core": i, "percent": round(p, 1)} for i, p in enumerate(cpu_percent)]

    return {
        "total_percent": round(psutil.cpu_percent(interval=0.1), 1),
        "cores": psutil.cpu_count(logical=True),
        "physical_cores": psutil.cpu_count(logical=False),
        "frequency_current": round(cpu_freq.current) if cpu_freq else None,
        "frequency_max": round(cpu_freq.max) if cpu_freq else None,
        "load_avg_1m": round(load_avg[0], 2),
        "load_avg_5m": round(load_avg[1], 2),
        "load_avg_15m": round(load_avg[2], 2),
        "per_core": per_core,
        "ctx_switches": cpu_stats.ctx_switches,
        "interrupts": cpu_stats.interrupts,
    }

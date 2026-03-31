import os
import time
import platform
from datetime import datetime

from flask import Flask, render_template, jsonify
import psutil

app = Flask(__name__)


def get_system_info():
    """Собирает всю информацию о системе"""

    # CPU информация
    cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
    cpu_freq = psutil.cpu_freq()
    cpu_stats = psutil.cpu_stats()

    # Загрузка по ядрам (в процентах)
    cpu_per_core = []
    for i, percent in enumerate(cpu_percent):
        cpu_per_core.append({"core": i, "percent": percent})

    # Общая загрузка CPU
    cpu_total = psutil.cpu_percent(interval=0.5)

    # Load average (1, 5, 15 минут)
    load_avg = psutil.getloadavg() if hasattr(psutil, "getloadavg") else (0, 0, 0)

    # Температура CPU (если доступна)
    cpu_temp = None
    if hasattr(psutil, "sensors_temperatures"):
        temps = psutil.sensors_temperatures()
        if "coretemp" in temps:
            cpu_temp = temps["coretemp"][0].current
        elif "cpu_thermal" in temps:
            cpu_temp = temps["cpu_thermal"][0].current

    # Память
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()

    # Диски
    disks = []
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disks.append(
                {
                    "device": partition.device,
                    "mount": partition.mountpoint,
                    "total": usage.total,
                    "used": usage.used,
                    "free": usage.free,
                    "percent": usage.percent,
                }
            )
        except PermissionError:
            continue

    # Сеть
    net_io = psutil.net_io_counters()

    # Процессы (топ по CPU)
    processes = []
    for proc in sorted(
        psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]),
        key=lambda p: p.info["cpu_percent"] or 0,
        reverse=True,
    )[:10]:
        try:
            processes.append(
                {
                    "pid": proc.info["pid"],
                    "name": proc.info["name"],
                    "cpu": proc.info["cpu_percent"] or 0,
                    "memory": proc.info["memory_percent"] or 0,
                }
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # Uptime
    boot_time = psutil.boot_time()
    uptime_seconds = time.time() - boot_time
    uptime_days = int(uptime_seconds // 86400)
    uptime_hours = int((uptime_seconds % 86400) // 3600)
    uptime_minutes = int((uptime_seconds % 3600) // 60)

    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "hostname": platform.node(),
        "system": f"{platform.system()} {platform.release()}",
        "python_version": platform.python_version(),
        "cpu": {
            "total_percent": cpu_total,
            "cores": psutil.cpu_count(logical=True),
            "physical_cores": psutil.cpu_count(logical=False),
            "frequency": {
                "current": cpu_freq.current if cpu_freq else None,
                "max": cpu_freq.max if cpu_freq else None,
            },
            "load_avg": {
                "1min": load_avg[0],
                "5min": load_avg[1],
                "15min": load_avg[2],
            },
            "per_core": cpu_per_core,
            "temperature": cpu_temp,
            "ctx_switches": cpu_stats.ctx_switches,
            "interrupts": cpu_stats.interrupts,
        },
        "memory": {
            "total": memory.total,
            "available": memory.available,
            "used": memory.used,
            "percent": memory.percent,
            "swap_total": swap.total,
            "swap_used": swap.used,
            "swap_percent": swap.percent,
        },
        "disks": disks,
        "network": {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv,
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv,
        },
        "processes": processes,
        "uptime": {
            "days": uptime_days,
            "hours": uptime_hours,
            "minutes": uptime_minutes,
            "seconds": int(uptime_seconds),
        },
    }


@app.route("/")
def index():
    """Главная страница с дашбордом"""
    return render_template("index.html")


@app.route("/api/stats")
def api_stats():
    """API для получения статистики в JSON формате"""
    return jsonify(get_system_info())


@app.route("/health")
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})


if __name__ == "__main__":
    # Для продакшена используйте gunicorn или waitress
    # app.run(host='0.0.0.0', port=5000, debug=False)

    # Для разработки:
    app.run(host="0.0.0.0", port=5000, debug=True)

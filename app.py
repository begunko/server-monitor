"""Server Monitor — главный файл приложения"""

import time
from datetime import datetime
import platform

from flask import Flask, render_template, jsonify

from monitors.cpu import get_cpu_stats
from monitors.memory import get_memory_stats
from monitors.gpu import get_gpu_stats
from monitors.disks import get_disk_stats
from monitors.network import get_network_stats, ping_hosts
from monitors.sensors import (
    get_sensors_raw_output,
    extract_temps,
    get_cpu_temp,
    get_cpu_temps_by_socket,
)
from monitors.processes import get_top_processes
from monitors.alerts import check_alerts

app = Flask(__name__)


def get_system_info():
    """Собирает всю статистику системы"""
    # Базовые данные
    cpu = get_cpu_stats()
    memory = get_memory_stats()
    disks = get_disk_stats()
    network = get_network_stats()
    pings = ping_hosts()

    # ОДИН вызов sensors -u для всего
    sensors_output = get_sensors_raw_output()

    # Температуры из sensors
    all_temps = extract_temps(sensors_output)
    cpu_temp = get_cpu_temp(all_temps)
    socket_temps = get_cpu_temps_by_socket(sensors_output)

    # GPU — передаём тот же вывод sensors
    gpu = get_gpu_stats(sensors_output)

    # Процессы
    processes = get_top_processes()

    # Алерты
    alerts = check_alerts(cpu_temp, gpu, memory["percent"])

    # Uptime
    boot_time = __import__("psutil").boot_time()
    uptime_seconds = int(time.time() - boot_time)

    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "hostname": platform.node(),
        "system": f"{platform.system()} {platform.release()}",
        "cpu": {
            **cpu,
            "temperature": cpu_temp,
            "socket_temps": socket_temps,
        },
        "all_temps": all_temps,
        "gpu": gpu,
        "memory": memory,
        "disks": disks,
        "network": network,
        "pings": pings,
        "processes": processes,
        "uptime_seconds": uptime_seconds,
        "alerts": alerts,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stats")
def api_stats():
    return jsonify(get_system_info())


@app.route("/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})


if __name__ == "__main__":
    sensors_output = get_sensors_raw_output()
    socket_temps = get_cpu_temps_by_socket(sensors_output)
    gpu_test = get_gpu_stats(sensors_output)

    print(f"[INFO] CPU Socket temps: {socket_temps}")
    print(f"[INFO] GPUs found: {len(gpu_test)}")
    for g in gpu_test:
        print(
            f"  - {g['name']} (driver: {g['driver']}, temp: {g.get('temperature')}°C, voltage: {g.get('voltage')}V)"
        )

    app.run(host="0.0.0.0", port=5000, debug=False)

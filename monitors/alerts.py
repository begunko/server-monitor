"""Проверка порогов и генерация алертов"""

from config import THRESHOLDS


def check_alerts(cpu_temp, gpu_stats, memory_percent):
    alerts = []

    if cpu_temp and cpu_temp > THRESHOLDS["cpu_temp"]:
        alerts.append(
            {
                "source": "CPU",
                "message": f"Температура {cpu_temp}°C",
                "level": "danger",
            }
        )

    for gpu in gpu_stats:
        if gpu.get("temperature") and gpu["temperature"] > THRESHOLDS["gpu_temp"]:
            alerts.append(
                {
                    "source": f"GPU {gpu['index']} ({gpu.get('driver', 'unknown')})",
                    "message": f"Температура {gpu['temperature']}°C",
                    "level": "danger",
                }
            )

    if memory_percent > THRESHOLDS["memory_percent"]:
        alerts.append(
            {
                "source": "RAM",
                "message": f"Загрузка {memory_percent}%",
                "level": "warning",
            }
        )

    return alerts

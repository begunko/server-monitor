"""Конфигурация и пороговые значения для алертов"""

THRESHOLDS = {
    "cpu_temp": 75,
    "gpu_temp": 80,
    "cpu_percent": 90,
    "memory_percent": 90,
    "disk_percent": 85,
}

LOG_DIR_NAME = ".server-monitor"
PEAK_LOG_NAME = "peaks.csv"

"""Сбор статистики GPU: Nouveau и NVIDIA (регулярки)"""

import subprocess
import re


def _get_gpu_nvidia_ml():
    """GPU через проприетарный драйвер NVIDIA"""
    try:
        import pynvml

        pynvml.nvmlInit()
    except Exception:
        return []

    gpus = []
    for i in range(pynvml.nvmlDeviceGetCount()):
        handle = pynvml.nvmlDeviceGetHandleByIndex(i)
        name = pynvml.nvmlDeviceGetName(handle)
        mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
        temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
        power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000
        fan_speed = None
        try:
            fan_speed = pynvml.nvmlDeviceGetFanSpeed(handle)
        except Exception:
            pass
        gpus.append(
            {
                "index": i,
                "name": name,
                "driver": "nvidia",
                "temperature": temp,
                "gpu_util": util.gpu,
                "memory_util": util.memory,
                "memory_total": mem_info.total,
                "memory_used": mem_info.used,
                "memory_free": mem_info.free,
                "power_watts": round(power, 1),
                "fan_speed": fan_speed,
            }
        )
    return gpus


def _parse_nouveau(sensors_output=None):
    """Через регулярки ищет температуру и напряжение GPU в выводе sensors -u"""
    if sensors_output is None:
        try:
            sensors_output = subprocess.check_output(
                "sensors -u", shell=True, text=True, timeout=5
            )
        except Exception:
            return []

    # Проверяем, есть ли вообще nouveau
    if "nouveau" not in sensors_output:
        return []

    # Простейшая регулярка: ищем temp1_input в блоке после nouveau-...
    temp_match = re.search(
        r"nouveau.*?temp1_input:\s+([\d.]+)", sensors_output, re.DOTALL
    )
    temp = round(float(temp_match.group(1)), 1) if temp_match else None

    volt_match = re.search(
        r"nouveau.*?in0_input:\s+([\d.]+)", sensors_output, re.DOTALL
    )
    voltage = round(float(volt_match.group(1)), 3) if volt_match else None

    return [
        {
            "index": 0,
            "name": "NVIDIA GeForce GT 730 (Nouveau)",
            "driver": "nouveau",
            "temperature": temp,
            "gpu_util": None,
            "memory_util": None,
            "memory_total": None,
            "memory_used": None,
            "memory_free": None,
            "power_watts": None,
            "fan_speed": None,
            "voltage": voltage,
        }
    ]


def get_gpu_stats(sensors_output=None):
    """Основной метод"""
    nvidia = _get_gpu_nvidia_ml()
    if nvidia:
        return nvidia
    return _parse_nouveau(sensors_output)

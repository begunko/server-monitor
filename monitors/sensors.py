"""Парсинг температур через sensors -u (регулярки, просто и надёжно)"""

import subprocess
import re


def get_sensors_raw_output():
    """Возвращает сырой вывод sensors -u как строку"""
    try:
        return subprocess.check_output("sensors -u", shell=True, text=True, timeout=5)
    except Exception:
        return ""


def extract_temps(sensors_output=None):
    """Извлекает ВСЕ температуры из вывода sensors -u."""
    if sensors_output is None:
        sensors_output = get_sensors_raw_output()

    temps = []
    current_chip = None
    current_subchip = None

    for raw_line in sensors_output.split("\n"):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        # Определяем уровень по отступу
        indent = len(raw_line) - len(raw_line.lstrip(" "))

        if indent == 0:
            # Чип: "coretemp-isa-0000", "nouveau-pci-0200"
            current_chip = stripped.rstrip(":")
            current_subchip = None

        elif indent == 2 and ":" in stripped:
            key, _, val = stripped.partition(": ")
            key = key.strip()
            val = val.strip()

            if key == "Adapter" or not val:
                if not val:
                    current_subchip = key  # подсекция: "Package id 0:"
                continue

            # Значение на 2-м уровне
            try:
                val = float(val)
            except ValueError:
                pass

            if (
                "temp" in key.lower()
                and "input" in key.lower()
                and isinstance(val, (int, float))
            ):
                label = f"{current_chip}: {key}" if current_chip else key
                label = label.replace("_input", "").replace("temp", "T°")
                temps.append(
                    {
                        "chip": current_chip or "",
                        "sensor": key,
                        "value": round(val, 1),
                        "label": label,
                    }
                )

        elif indent == 4 and ":" in stripped and current_subchip:
            key, _, val = stripped.partition(": ")
            key = key.strip()
            val = val.strip()
            if not val:
                continue
            try:
                val = float(val)
            except ValueError:
                pass

            if (
                "temp" in key.lower()
                and "input" in key.lower()
                and isinstance(val, (int, float))
            ):
                label = f"{current_chip}: {current_subchip}: {key}"
                label = label.replace("_input", "").replace("temp", "T°")
                temps.append(
                    {
                        "chip": current_chip or "",
                        "sensor": key,
                        "value": round(val, 1),
                        "label": label,
                    }
                )

    return sorted(temps, key=lambda x: x["value"], reverse=True)


def get_cpu_temps_by_socket(sensors_output=None):
    """
    Через регулярки ищет Package id 0 и Package id 1.
    Возвращает {0: temp, 1: temp}
    """
    if sensors_output is None:
        sensors_output = get_sensors_raw_output()

    socket_temps = {}

    # Ищем "Package id 0:\n  temp1_input: XX.X"
    pattern = r"coretemp-isa-(\d+).*?Package id \d+:\s*\n\s+temp1_input:\s+([\d.]+)"
    matches = re.findall(pattern, sensors_output, re.DOTALL)
    for socket_str, temp_str in matches:
        socket_num = int(socket_str)
        socket_temps[socket_num] = round(float(temp_str), 1)

    return socket_temps


def get_cpu_temp(all_temps):
    """Максимальная температура CPU"""
    if not all_temps:
        return None
    package_temps = [t["value"] for t in all_temps if "Package" in t.get("label", "")]
    if package_temps:
        return max(package_temps)
    core_temps = [
        t["value"] for t in all_temps if "coretemp" in t.get("chip", "").lower()
    ]
    return max(core_temps) if core_temps else None

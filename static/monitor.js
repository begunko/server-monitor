/**
 * Форматирование байтов
 */
function formatBytes(b) {
  if (!b || b === 0) return "0 B";
  const k = 1024;
  const sizes = ["B", "KB", "MB", "GB", "TB"];
  const i = Math.floor(Math.log(b) / Math.log(k));
  return parseFloat((b / Math.pow(k, i)).toFixed(1)) + " " + sizes[i];
}

/**
 * Форматирование чисел с разделителями
 */
function formatNum(n) {
  return new Intl.NumberFormat().format(n || 0);
}

/**
 * Класс для прогресс-бара
 */
function barClass(v) {
  return v < 50 ? "low" : v < 80 ? "mid" : "high";
}

/**
 * Класс для блока ядра
 */
function coreClass(v) {
  return v < 10 ? "val-0" : v < 40 ? "val-1" : v < 75 ? "val-2" : "val-3";
}

/**
 * Группировка ядер по физическим сокетам
 */
function renderCoresBySocket(
  perCoreData,
  physicalCoresCount,
  totalLogicalCores,
  socketTemps,
) {
  const container = document.getElementById("cpu-sockets-container");
  if (!perCoreData || perCoreData.length === 0) {
    container.innerHTML = "";
    return;
  }

  // Если нет физических ядер или один сокет — показываем просто все
  if (!physicalCoresCount || physicalCoresCount <= totalLogicalCores / 2 + 1) {
    container.innerHTML = `
            <div class="socket-section">
                <h3>Все ядра</h3>
                <div class="core-grid">
                    ${perCoreData
                      .map(
                        (c) =>
                          `<div class="core-block ${coreClass(c.percent)}">
                            <div class="num">${c.percent}%</div>
                            <div class="pct">C${c.core}</div>
                        </div>`,
                      )
                      .join("")}
                </div>
            </div>`;
    return;
  }

  // Два сокета
  const logicalPerSocket = totalLogicalCores / 2;
  let html = "";

  for (let socket = 0; socket < 2; socket++) {
    const start = socket * logicalPerSocket;
    const end = start + logicalPerSocket;
    const socketCores = perCoreData.slice(start, end);
    const socketTemp =
      socketTemps && socketTemps[socket] ? socketTemps[socket] + "°C" : "N/A";

    html += `
            <div class="socket-section">
                <h3>🔌 Процессор ${socket + 1} (Socket ${socket}) — <span style="color: var(--accent);">${socketTemp}</span></h3>
                <div class="core-grid">
                    ${socketCores
                      .map(
                        (c) =>
                          `<div class="core-block ${coreClass(c.percent)}">
                            <div class="num">${c.percent}%</div>
                            <div class="pct">C${c.core}</div>
                        </div>`,
                      )
                      .join("")}
                </div>
            </div>`;
  }

  container.innerHTML = html;
}

/**
 * Главная функция обновления
 */
function update() {
  fetch("/api/stats")
    .then((r) => r.json())
    .then((d) => {
      // === Шапка ===
      document.getElementById("hostname").textContent = d.hostname;
      document.getElementById("system").textContent = d.system;
      const u = d.uptime_seconds;
      const dd = Math.floor(u / 86400);
      const hh = Math.floor((u % 86400) / 3600);
      const mm = Math.floor((u % 3600) / 60);
      document.getElementById("uptime").textContent = `${dd}д ${hh}ч ${mm}м`;

      // === Алерты ===
      const ac = document.getElementById("alert-container");
      ac.innerHTML = d.alerts
        .map(
          (a) =>
            `<div class="alert ${a.level === "danger" ? "" : "warning"}">
                        <b>${a.source}:</b> ${a.message}
                    </div>`,
        )
        .join("");

      // === CPU ===
      document.getElementById("cpu-cores").textContent = d.cpu.cores;
      document.getElementById("cpu-total-val").textContent =
        d.cpu.total_percent + "%";
      const ctb = document.getElementById("cpu-total-bar");
      ctb.style.width = d.cpu.total_percent + "%";
      ctb.textContent = d.cpu.total_percent + "%";
      ctb.className = "bar-fill " + barClass(d.cpu.total_percent);

      document.getElementById("cpu-freq").textContent = d.cpu.frequency_current
        ? d.cpu.frequency_current + " / " + d.cpu.frequency_max + " MHz"
        : "N/A";

      // Температура CPU (максимальная из сокетов)
      const cpuTempDisplay = d.cpu.socket_temps
        ? `Socket 0: ${d.cpu.socket_temps[0] || "N/A"}°C | Socket 1: ${d.cpu.socket_temps[1] || "N/A"}°C`
        : d.cpu.temperature
          ? d.cpu.temperature + "°C"
          : "N/A";
      document.getElementById("cpu-temp").textContent = cpuTempDisplay;

      document.getElementById("load-avg").textContent =
        d.cpu.load_avg_1m +
        " / " +
        d.cpu.load_avg_5m +
        " / " +
        d.cpu.load_avg_15m;
      document.getElementById("ctx-sw").textContent = formatNum(
        d.cpu.ctx_switches,
      );

      // Отрисовка ядер по сокетам
      renderCoresBySocket(
        d.cpu.per_core,
        d.cpu.physical_cores,
        d.cpu.cores,
        d.cpu.socket_temps,
      );

      // === GPU ===
      document.getElementById("gpu-count").textContent = d.gpu.length;
      const gc = document.getElementById("gpu-container");
      if (d.gpu.length === 0) {
        gc.innerHTML = '<p class="text-muted">GPU не обнаружены</p>';
      } else {
        gc.innerHTML = d.gpu
          .map((g) => {
            const driverBadge =
              g.driver === "nouveau"
                ? '<span style="color:#888; font-size:0.7em;">[Nouveau]</span>'
                : '<span style="color:var(--green); font-size:0.7em;">[NVIDIA]</span>';

            return `
                    <div class="gpu-card">
                        <div class="row"><b>${g.name}</b> ${driverBadge}</div>
                        <div class="row"><span>Температура</span><span style="color:${g.temperature > 70 ? "var(--red)" : "var(--green)"}">${g.temperature || "N/A"}°C</span></div>
                        ${g.voltage ? `<div class="row"><span>Напряжение</span><span>${g.voltage} V</span></div>` : ""}
                        ${
                          g.gpu_util !== null
                            ? `
                        <div class="row"><span>GPU Util</span><span>${g.gpu_util}%</span></div>
                        <div class="bar"><div class="bar-fill ${barClass(g.gpu_util)}" style="width:${g.gpu_util}%"></div></div>
                        `
                            : '<div class="row"><span>Утилизация</span><span class="text-muted">N/A (Nouveau)</span></div>'
                        }
                        ${
                          g.memory_total
                            ? `
                        <div class="row"><span>VRAM</span><span>${formatBytes(g.memory_used)} / ${formatBytes(g.memory_total)}</span></div>
                        <div class="bar"><div class="bar-fill ${barClass(g.memory_util)}" style="width:${g.memory_util}%"></div></div>
                        `
                            : ""
                        }
                        ${g.power_watts ? `<div class="row"><span>Power</span><span>${g.power_watts} W</span></div>` : ""}
                        ${g.fan_speed ? `<div class="row"><span>Fan</span><span>${g.fan_speed}%</span></div>` : ""}
                    </div>
                `;
          })
          .join("");
      }

      // === RAM ===
      document.getElementById("ram-val").textContent = d.memory.percent + "%";
      const rb = document.getElementById("ram-bar");
      rb.style.width = d.memory.percent + "%";
      rb.textContent = d.memory.percent + "%";
      rb.className = "bar-fill " + barClass(d.memory.percent);
      document.getElementById("ram-total").textContent =
        formatBytes(d.memory.total_gb * 1024 * 1024 * 1024) +
        " / " +
        formatBytes(d.memory.available_gb * 1024 * 1024 * 1024);

      // Swap
      document.getElementById("swap-val").textContent =
        d.memory.swap_percent + "%";
      const sb = document.getElementById("swap-bar");
      sb.style.width = d.memory.swap_percent + "%";
      sb.textContent = d.memory.swap_percent + "%";
      sb.className = "bar-fill " + barClass(d.memory.swap_percent);

      // === Сеть ===
      document.getElementById("net-sent").textContent = formatBytes(
        d.network.sent_mb * 1024 * 1024,
      );
      document.getElementById("net-recv").textContent = formatBytes(
        d.network.recv_mb * 1024 * 1024,
      );

      // Пинги
      const pc = document.getElementById("ping-container");
      pc.innerHTML = d.pings
        .map(
          (p) =>
            `<div class="row">
                    <span>${p.label} (${p.ip})</span>
                    <span class="${p.ping_ms ? "ping-ok" : "ping-fail"}">
                        ${p.ping_ms ? p.ping_ms + " ms" : "❌ нет ответа"}
                    </span>
                </div>`,
        )
        .join("");

      const pingOk = d.pings.every((p) => p.ping_ms);
      document.getElementById("ping-status").innerHTML = pingOk
        ? '<span class="dot green"></span> Сеть ОК'
        : '<span class="dot red"></span> Проблемы';

      // === Температуры ===
      const tg = document.getElementById("temps-grid");
      tg.innerHTML = d.all_temps
        .map(
          (t) =>
            `<div class="temp-block">
                    <div class="temp-label">${t.label}</div>
                    <div class="temp-value" style="color:${t.value > 70 ? "var(--red)" : t.value > 50 ? "var(--yellow)" : "var(--green)"}">${t.value}°C</div>
                </div>`,
        )
        .join("");

      // === Диски ===
      const dc = document.getElementById("disks-container");
      dc.innerHTML = d.disks
        .map(
          (dd) => `
                <div class="disk-row">
                    <div class="row"><b>${dd.device}</b> (${dd.mount}) <span>${dd.percent}%</span></div>
                    <div class="bar"><div class="bar-fill ${barClass(dd.percent)}" style="width:${dd.percent}%">${dd.percent}%</div></div>
                    <div class="row disk-info">
                        <span>Всего: ${formatBytes(dd.total)}</span>
                        <span>Свободно: ${formatBytes(dd.free)}</span>
                    </div>
                </div>
            `,
        )
        .join("");

      // === Процессы ===
      const pt = document.getElementById("processes-tbody");
      pt.innerHTML = d.processes
        .map(
          (p) =>
            `<tr>
                    <td>${p.pid}</td>
                    <td>${p.name}</td>
                    <td style="color:${p.cpu > 50 ? "var(--red)" : "inherit"}">${p.cpu}%</td>
                    <td>${p.memory}%</td>
                    <td>${p.rss_mb} MB</td>
                </tr>`,
        )
        .join("");
    })
    .catch((err) => {
      console.error("Ошибка получения данных:", err);
    });
}

// Запуск
document.addEventListener("DOMContentLoaded", () => {
  update();
  setInterval(update, 2000);
});

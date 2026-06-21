const API = {
    latest: "/api/latest",
    history: "/api/history",
    events: "/api/events",
    stats: "/api/stats"
};

function safeText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
}

function safeClassBadge(id, className, text) {
    const el = document.getElementById(id);
    if (!el) return;

    el.className = `badge ${className}`;
    el.textContent = text;
}

function safeProgress(id, percentage) {
    const el = document.getElementById(id);
    if (!el) return;

    const safe = Math.max(0, Math.min(100, Number(percentage) || 0));
    el.style.width = `${safe}%`;
}

function formatDate(dateString) {
    if (!dateString) return "No disponible";

    try {
        const date = new Date(dateString);
        return date.toLocaleString("es-BO", {
            day: "2-digit",
            month: "2-digit",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit"
        });
    } catch {
        return "No disponible";
    }
}

function relativeTime(dateString) {
    if (!dateString) return "Esperando datos";

    const date = new Date(dateString);
    const now = new Date();
    const diffSeconds = Math.floor((now - date) / 1000);

    if (diffSeconds < 10) return "Hace unos segundos";
    if (diffSeconds < 60) return `Hace ${diffSeconds} segundos`;

    const minutes = Math.floor(diffSeconds / 60);
    if (minutes < 60) return `Hace ${minutes} min`;

    const hours = Math.floor(minutes / 60);
    return `Hace ${hours} h`;
}

async function fetchJSON(url) {
    const response = await fetch(url, { cache: "no-store" });

    if (!response.ok) {
        throw new Error(`Error HTTP ${response.status}`);
    }

    return response.json();
}

async function fetchLatestData() {
    try {
        const payload = await fetchJSON(API.latest);

        if (!payload.success || !payload.data) {
            console.warn("No hay datos recientes");
            return;
        }

        updateDashboardUI(payload.data, payload.computed || {});
    } catch (error) {
        console.error("Error cargando /api/latest:", error);
    }
}

function updateDashboardUI(data, computed) {
    const gasValue = Number(data.gas_value || 0);
    const potValue = Number(data.pot_value || 0);
    const rainDetected = Boolean(data.rain_detected);

    const gasPercentage = computed.gas_percentage ?? ((gasValue / 4095) * 100);
    const potPercentage = computed.pot_percentage ?? ((potValue / 4095) * 100);

    safeText("gas-value", gasValue);
    safeText("gas-percent", `${gasPercentage.toFixed(2)}%`);
    safeProgress("gas-progress", gasPercentage);

    if (computed.gas_alert) {
        safeClassBadge("gas-status", "danger", "Gas detectado");
        safeClassBadge("led-status", "danger", "ON");
        safeClassBadge("buzzer-status", "danger", "ON");
    } else {
        safeClassBadge("gas-status", "success", "Normal");
        safeClassBadge("led-status", "neutral", "OFF");
        safeClassBadge("buzzer-status", "neutral", "OFF");
    }

    safeText("rain-value", rainDetected ? "Detectada" : "Seco");

    if (rainDetected) {
        safeClassBadge("rain-status", "info", "Agua detectada");
    } else {
        safeClassBadge("rain-status", "success", "Seco");
    }

    safeText("pot-percent", `${potPercentage.toFixed(0)}%`);
    safeText("pot-value", `${potValue} / 4095`);
    safeProgress("pot-progress", potPercentage);

    safeText("last-update", formatDate(data.created_at));
    safeText("last-update-relative", relativeTime(data.created_at));
}

async function loadEvents() {
    const tbody = document.getElementById("events-table-body");
    if (!tbody) return;

    try {
        const payload = await fetchJSON(API.events);
        const events = payload.events || [];

        if (!events.length) {
            tbody.innerHTML = `<tr><td colspan="4">No hay eventos registrados.</td></tr>`;
            return;
        }

        tbody.innerHTML = events.slice(0, 8).map(event => {
            const severity = event.severity || "info";
            const badge = severity === "high"
                ? "danger"
                : severity === "medium"
                    ? "warning"
                    : severity === "low"
                        ? "success"
                        : "info";

            return `
                <tr>
                    <td>${formatDate(event.timestamp)}</td>
                    <td>${event.title || "Evento"}</td>
                    <td>${event.description || "Sin detalle"}</td>
                    <td><span class="badge ${badge}">${severity}</span></td>
                </tr>
            `;
        }).join("");
    } catch (error) {
        console.error("Error cargando eventos:", error);
        tbody.innerHTML = `<tr><td colspan="4">No se pudieron cargar los eventos.</td></tr>`;
    }
}

async function refreshDashboard() {
    await fetchLatestData();

    if (typeof refreshCharts === "function") {
        await refreshCharts();
    }

    await loadEvents();
}

document.addEventListener("DOMContentLoaded", () => {
    refreshDashboard();
    setInterval(refreshDashboard, 5000);
});

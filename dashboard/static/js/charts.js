let gasChart = null;
let potChart = null;

function getChartCanvas(id) {
    const canvas = document.getElementById(id);
    return canvas ? canvas.getContext("2d") : null;
}

function makeGradient(ctx, colorStart, colorEnd) {
    const gradient = ctx.createLinearGradient(0, 0, 0, 260);
    gradient.addColorStop(0, colorStart);
    gradient.addColorStop(1, colorEnd);
    return gradient;
}

function buildLineChart(ctx, label, labels, data, color, fillColor) {
    return new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [{
                label,
                data,
                borderColor: color,
                backgroundColor: fillColor,
                borderWidth: 2.4,
                tension: 0.42,
                fill: true,
                pointRadius: 2,
                pointHoverRadius: 5,
                pointBackgroundColor: color,
                pointBorderColor: "#0f172a",
                pointBorderWidth: 1.5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: {
                mode: "index",
                intersect: false
            },
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        color: "#cbd5e1",
                        usePointStyle: true,
                        boxWidth: 8,
                        font: {
                            size: 12,
                            weight: "600"
                        }
                    }
                },
                tooltip: {
                    backgroundColor: "rgba(15, 23, 42, 0.92)",
                    titleColor: "#f8fafc",
                    bodyColor: "#cbd5e1",
                    borderColor: "rgba(96, 165, 250, 0.25)",
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 12
                }
            },
            scales: {
                x: {
                    grid: {
                        display: false
                    },
                    ticks: {
                        color: "#94a3b8",
                        maxTicksLimit: 6,
                        font: {
                            size: 11
                        }
                    },
                    border: {
                        color: "rgba(148, 163, 184, 0.12)"
                    }
                },
                y: {
                    beginAtZero: true,
                    grid: {
                        color: "rgba(148, 163, 184, 0.10)"
                    },
                    ticks: {
                        color: "#94a3b8",
                        font: {
                            size: 11
                        }
                    },
                    border: {
                        color: "rgba(148, 163, 184, 0.12)"
                    }
                }
            }
        }
    });
}

function formatChartTime(dateString) {
    if (!dateString) return "--:--";

    try {
        const date = new Date(dateString);
        return date.toLocaleTimeString("es-BO", {
            hour: "2-digit",
            minute: "2-digit"
        });
    } catch {
        return "--:--";
    }
}

async function refreshCharts() {
    const gasCtx = getChartCanvas("gasChart");
    const potCtx = getChartCanvas("potChart");

    if (!gasCtx && !potCtx) return;

    try {
        const response = await fetch("/api/history", { cache: "no-store" });
        const payload = await response.json();

        const history = payload.history || [];
        const ordered = [...history].reverse();

        const labels = ordered.map(item => formatChartTime(item.created_at || item.timestamp));

        const gasData = ordered.map(item => Number(item.gas_value || 0));

        const potData = ordered.map(item => {
            const pot = Number(item.pot_value || 0);
            return Number(((pot / 4095) * 100).toFixed(2));
        });

        if (gasCtx) {
            if (gasChart) gasChart.destroy();

            const gasGradient = makeGradient(
                gasCtx,
                "rgba(34, 211, 238, 0.28)",
                "rgba(34, 211, 238, 0.01)"
            );

            gasChart = buildLineChart(
                gasCtx,
                "Gas MQ-2",
                labels,
                gasData,
                "#22d3ee",
                gasGradient
            );
        }

        if (potCtx) {
            if (potChart) potChart.destroy();

            const potGradient = makeGradient(
                potCtx,
                "rgba(139, 92, 246, 0.30)",
                "rgba(139, 92, 246, 0.01)"
            );

            potChart = buildLineChart(
                potCtx,
                "Potenciómetro (%)",
                labels,
                potData,
                "#8b5cf6",
                potGradient
            );
        }
    } catch (error) {
        console.error("Error cargando gráficos:", error);
    }
}
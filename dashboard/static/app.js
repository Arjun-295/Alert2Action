/**
 * ACOD Dashboard — Client Application
 * =====================================
 * Manages WebSocket connection, real-time event rendering,
 * stat updates, and the live clock.
 */

(function () {
    "use strict";

    // ── DOM References ──
    const elements = {
        feed:           document.getElementById("event-feed"),
        emptyState:     document.getElementById("empty-state"),
        btnClear:       document.getElementById("btn-clear"),
        connBadge:      document.getElementById("connection-badge"),
        connText:       document.getElementById("connection-text"),
        clock:          document.getElementById("clock"),
        valTotal:       document.getElementById("val-total"),
        valDispatched:  document.getElementById("val-dispatched"),
        valFailed:      document.getElementById("val-failed"),
        valErrors:      document.getElementById("val-errors"),
        valLatency:     document.getElementById("val-latency"),
        statTotal:      document.getElementById("stat-total"),
        statDispatched: document.getElementById("stat-dispatched"),
        statFailed:     document.getElementById("stat-failed"),
        statErrors:     document.getElementById("stat-errors"),
        statLatency:    document.getElementById("stat-latency"),
    };

    let ws = null;
    let reconnectTimer = null;

    // ── Clock ──
    function updateClock() {
        const now = new Date();
        elements.clock.textContent = now.toLocaleTimeString("en-US", {
            hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit",
        });
    }
    setInterval(updateClock, 1000);
    updateClock();

    // ── WebSocket Connection ──
    function connect() {
        const protocol = location.protocol === "https:" ? "wss:" : "ws:";
        ws = new WebSocket(`${protocol}//${location.host}/ws`);

        ws.onopen = () => {
            setConnectionStatus("connected", "Live");
            if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
        };

        ws.onclose = () => {
            setConnectionStatus("disconnected", "Disconnected");
            scheduleReconnect();
        };

        ws.onerror = () => {
            setConnectionStatus("disconnected", "Error");
        };

        ws.onmessage = (event) => {
            const msg = JSON.parse(event.data);

            if (msg.type === "init") {
                updateStats(msg.stats);
                if (msg.recent_events && msg.recent_events.length > 0) {
                    msg.recent_events.reverse().forEach((evt) => addEventCard(evt, false));
                }
            } else if (msg.type === "event") {
                addEventCard(msg.data, true);
                // Re-fetch stats after each event
                fetchStats();
            }
        };
    }

    function scheduleReconnect() {
        if (!reconnectTimer) {
            reconnectTimer = setTimeout(() => { reconnectTimer = null; connect(); }, 3000);
        }
    }

    function setConnectionStatus(cls, text) {
        elements.connBadge.className = "connection-badge " + cls;
        elements.connText.textContent = text;
    }

    // ── Stats ──
    async function fetchStats() {
        try {
            const resp = await fetch("/api/stats");
            const stats = await resp.json();
            updateStats(stats);
        } catch { /* silently retry next time */ }
    }

    function updateStats(stats) {
        animateStat(elements.valTotal,      elements.statTotal,      stats.total_events);
        animateStat(elements.valDispatched,  elements.statDispatched, stats.dispatched);
        animateStat(elements.valFailed,      elements.statFailed,     stats.failed);
        animateStat(elements.valErrors,      elements.statErrors,     stats.errors);
        animateStat(elements.valLatency,     elements.statLatency,    stats.avg_latency_ms);
    }

    function animateStat(valueEl, cardEl, newValue) {
        const display = typeof newValue === "number" && !Number.isInteger(newValue)
            ? newValue.toFixed(1)
            : String(newValue);

        if (valueEl.textContent !== display) {
            valueEl.textContent = display;
            cardEl.classList.remove("flash");
            void cardEl.offsetWidth; // force reflow
            cardEl.classList.add("flash");
        }
    }

    // ── Event Cards ──
    function addEventCard(evt, prepend) {
        // Hide empty state
        if (elements.emptyState) {
            elements.emptyState.style.display = "none";
        }

        const card = document.createElement("div");
        card.className = "event-card";

        const statusClass = getStatusBarClass(evt.status);
        const badgeClass  = getTypeBadgeClass(evt.event_type);
        const typeEmoji   = getTypeEmoji(evt.event_type);
        const statusLabel = formatStatus(evt.status);

        card.innerHTML = `
            <div class="event-bar ${statusClass}"></div>
            <div class="event-body">
                <div class="event-title">
                    <span class="event-type-badge ${badgeClass}">${typeEmoji} ${formatType(evt.event_type)}</span>
                    <span class="event-id">${evt.event_id || "—"}</span>
                </div>
                <div class="event-detail">
                    <span>📟 ${evt.device_id || "—"}</span>
                    <span>📍 ${evt.location || "—"}</span>
                    <span>💬 ${evt.detail || "—"}</span>
                </div>
            </div>
            <div class="event-meta">
                <span class="event-status status-${evt.status}">${statusLabel}</span>
                <span class="event-latency">${evt.latency_ms ? evt.latency_ms + " ms" : "—"}</span>
            </div>
        `;

        if (prepend) {
            elements.feed.prepend(card);
        } else {
            elements.feed.appendChild(card);
        }

        // Keep feed size manageable
        while (elements.feed.children.length > 50) {
            elements.feed.removeChild(elements.feed.lastChild);
        }
    }

    // ── Helpers ──
    function getStatusBarClass(status) {
        if (status === "dispatched")      return "dispatched";
        if (status === "dispatch_failed") return "failed";
        return "error";
    }

    function getTypeBadgeClass(type) {
        if (type === "panic_button")     return "badge-panic";
        if (type === "fire_alarm")       return "badge-fire";
        if (type === "gas_sensor")       return "badge-gas";
        if (type === "gunshot_detector") return "badge-gunshot";
        return "badge-default";
    }

    function getTypeEmoji(type) {
        const map = {
            panic_button:     "🔴",
            fire_alarm:       "🔥",
            gas_sensor:       "☣️",
            gunshot_detector: "💥",
        };
        return map[type] || "⚡";
    }

    function formatType(type) {
        return (type || "unknown").replace(/_/g, " ");
    }

    function formatStatus(status) {
        const map = {
            dispatched:       "✅ Dispatched",
            dispatch_failed:  "❌ Failed",
            error:            "⚠️ Error",
            validation_error: "⚠️ Invalid",
        };
        return map[status] || status;
    }

    // ── Clear feed ──
    elements.btnClear.addEventListener("click", () => {
        elements.feed.innerHTML = "";
        if (elements.emptyState) {
            const empty = document.createElement("div");
            empty.className = "empty-state";
            empty.id = "empty-state";
            empty.innerHTML = `
                <div class="empty-icon">📭</div>
                <p>Feed cleared. New events will appear here.</p>
            `;
            elements.feed.appendChild(empty);
        }
    });

    // ── Bootstrap ──
    connect();

})();

/**
 * ACOD Dashboard — Client Application
 * =====================================
 * Manages WebSocket connection, real-time event rendering,
 * spatial highlighting, and advanced actionable controls.
 */

(function () {
    "use strict";

    // ── DOM References ──
    const elements = {
        body:            document.body,
        feed:            document.getElementById("event-feed"),
        emptyState:      document.getElementById("empty-state"),
        btnClear:        document.getElementById("btn-clear"),
        connBadge:       document.getElementById("connection-badge"),
        connText:        document.getElementById("connection-text"),
        clock:           document.getElementById("clock"),
        valTotal:        document.getElementById("val-total"),
        valDispatched:   document.getElementById("val-dispatched"),
        valFailed:       document.getElementById("val-failed"),
        valErrors:       document.getElementById("val-errors"),
        valLatency:      document.getElementById("val-latency"),
        valSuccessRate:  document.getElementById("val-success-rate"),
        statTotal:       document.getElementById("stat-total"),
        statDispatched:  document.getElementById("stat-dispatched"),
        statFailed:      document.getElementById("stat-failed"),
        statErrors:      document.getElementById("stat-errors"),
        statLatency:     document.getElementById("stat-latency"),
        statSuccessRate: document.getElementById("stat-success-rate"),
        btnLockdown:     document.getElementById("btn-lockdown"),
        btnEvac:         document.getElementById("btn-evac"),
        banner:          document.getElementById("emergency-banner"),
    };

    let ws = null;
    let reconnectTimer = null;
    let audioCtx = null;
    
    // Track active event cards to allow live status updates
    const activeCards = new Map();

    // ── Audio Engine ──
    function playAlertSound(type = "normal") {
        try {
            if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();

            osc.connect(gain);
            gain.connect(audioCtx.destination);

            if (type === "emergency") {
                osc.type = "sawtooth";
                osc.frequency.setValueAtTime(440, audioCtx.currentTime);
                osc.frequency.exponentialRampToValueAtTime(880, audioCtx.currentTime + 0.1);
            } else {
                osc.type = "sine";
                osc.frequency.setValueAtTime(880, audioCtx.currentTime);
            }

            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + 0.5);

            osc.start();
            osc.stop(audioCtx.currentTime + 0.5);
        } catch (e) { /* Audio might be blocked by browser policy */ }
    }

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
                const isNew = !activeCards.has(msg.data.event_id);
                addEventCard(msg.data, true);
                
                if (msg.data.svg_id) {
                    highlightMap(msg.data.svg_id);
                }

                if (isNew && msg.data.status === "processing") {
                    playAlertSound(msg.data.event_type === "panic_button" ? "emergency" : "normal");
                }
                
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

    // ── Spatial Highlighting ──
    function highlightMap(svgId) {
        if (!svgId) return;
        const room = document.getElementById(svgId);
        if (room) {
            room.classList.add("highlight-alert");
            room.parentNode.appendChild(room);
            
            const label = document.querySelector(`.room-label[data-room="${svgId}"]`);
            if (label) label.classList.add("highlight-text");
        }
    }

    function clearHighlight(svgId) {
        if (!svgId) return;
        const room = document.getElementById(svgId);
        if (room) room.classList.remove("highlight-alert");
        const label = document.querySelector(`.room-label[data-room="${svgId}"]`);
        if (label) label.classList.remove("highlight-text");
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
        animateStat(elements.valTotal,       elements.statTotal,       stats.total_events);
        animateStat(elements.valDispatched,   elements.statDispatched,  stats.dispatched);
        animateStat(elements.valFailed,       elements.statFailed,      stats.failed);
        animateStat(elements.valErrors,       elements.statErrors,      stats.errors);
        animateStat(elements.valLatency,      elements.statLatency,     stats.avg_latency_ms);
        animateStat(elements.valSuccessRate,  elements.statSuccessRate, stats.success_rate);
    }

    function animateStat(valueEl, cardEl, newValue) {
        if (!valueEl) return;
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
    function addEventCard(evt, isLive) {
        if (elements.emptyState) {
            elements.emptyState.style.display = "none";
        }

        let card = activeCards.get(evt.event_id);
        const isNew = !card;

        if (isNew) {
            card = document.createElement("div");
            card.className = "event-card";
            card.dataset.id = evt.event_id;
            card.dataset.svg = evt.svg_id || "";
            activeCards.set(evt.event_id, card);
        }

        const statusClass = getStatusBarClass(evt.status);
        const badgeClass  = getTypeBadgeClass(evt.event_type);
        const typeEmoji   = getTypeEmoji(evt.event_type);
        const statusLabel = formatStatus(evt.status);
        const stepperHtml = renderStepper(evt.status);

        card.innerHTML = `
            <div class="event-bar ${statusClass}"></div>
            <div class="event-body">
                <div class="event-title">
                    <span class="event-type-badge ${badgeClass}">${typeEmoji} ${formatType(evt.event_type)}</span>
                    <span class="event-id">${evt.event_id || "—"}</span>
                </div>
                <div class="event-detail">
                    <span>👤 ${evt.personnel || "Unknown Personnel"}</span>
                    <span>📍 ${evt.location || "—"}</span>
                    <span>💬 ${evt.detail || "—"}</span>
                </div>
                ${stepperHtml}
                <button class="btn-ack" onclick="window.acknowledgeEvent('${evt.event_id}')">Acknowledge & Clear</button>
            </div>
            <div class="event-meta">
                <span class="event-status status-${evt.status}">${statusLabel}</span>
                <span class="event-latency">${evt.latency_ms ? evt.latency_ms + " ms" : "—"}</span>
            </div>
        `;

        if (isNew) {
            if (isLive) elements.feed.prepend(card);
            else elements.feed.appendChild(card);
        }

        while (elements.feed.children.length > 50) {
            const last = elements.feed.lastElementChild;
            if (last.dataset.id) activeCards.delete(last.dataset.id);
            elements.feed.removeChild(last);
        }
    }

    function renderStepper(status) {
        const stages = [
            { id: "ingested", label: "Ingest",   done: ["processing", "dispatched", "dispatch_failed", "error", "validation_error"].includes(status) },
            { id: "unified",  label: "Unify",    done: ["dispatched", "dispatch_failed", "error", "validation_error"].includes(status) },
            { id: "validated",label: "EIDO",     done: ["dispatched", "dispatch_failed", "error"].includes(status), fail: status === "validation_error" },
            { id: "dispatched",label: "Dispatch",done: status === "dispatched", fail: status === "dispatch_failed" || status === "error" },
        ];

        return `
            <div class="pipeline-stepper">
                ${stages.map((s, idx) => {
                    let cls = "step";
                    if (s.fail) cls += " failed";
                    else if (s.done) cls += " completed";
                    else if (idx === 0 || (idx > 0 && stages[idx-1].done)) cls += " active";
                    return `<div class="${cls}"><div class="step-label">${s.label}</div></div>`;
                }).join("")}
            </div>
        `;
    }

    // ── Action Handlers ──
    window.acknowledgeEvent = (eventId) => {
        const card = activeCards.get(eventId);
        if (card) {
            const svgId = card.dataset.svg;
            if (svgId) clearHighlight(svgId);
            
            card.style.opacity = "0.4";
            card.style.pointerEvents = "none";
            const btn = card.querySelector(".btn-ack");
            if (btn) btn.style.display = "none";
        }
    };

    elements.btnLockdown.onclick = () => {
        const active = elements.body.classList.toggle("state-lockdown");
        elements.banner.style.display = active ? "block" : "none";
        elements.banner.textContent = "LOCKDOWN ACTIVE";
        elements.banner.style.background = "#ff0000";
        elements.btnLockdown.textContent = active ? "End Lockdown" : "Activate Lockdown";
        if (active) playAlertSound("emergency");
    };

    elements.btnEvac.onclick = () => {
        const active = elements.body.classList.toggle("state-evacuation");
        elements.banner.style.display = active ? "block" : "none";
        elements.banner.textContent = "EVACUATION INITIATED";
        elements.banner.style.background = "#ff9900";
        elements.btnEvac.textContent = active ? "Cancel Evacuation" : "Initiate Evacuation";
        if (active) playAlertSound("emergency");
    };

    // ── Helpers ──
    function getStatusBarClass(status) {
        if (status === "dispatched")      return "dispatched";
        if (status === "dispatch_failed") return "failed";
        if (status === "processing")      return "processing";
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
        const map = { panic_button: "🔴", fire_alarm: "🔥", gas_sensor: "☣️", gunshot_detector: "💥" };
        return map[type] || "⚡";
    }

    function formatType(type) { return (type || "unknown").replace(/_/g, " "); }

    function formatStatus(status) {
        const map = { processing: "⏳ Processing...", dispatched: "✅ Dispatched", dispatch_failed: "❌ Failed", error: "⚠️ Error", validation_error: "⚠️ Invalid" };
        return map[status] || status;
    }

    elements.btnClear.addEventListener("click", () => {
        elements.feed.innerHTML = "";
        activeCards.clear();
        document.querySelectorAll(".highlight-alert").forEach(room => room.classList.remove("highlight-alert"));
        document.querySelectorAll(".highlight-text").forEach(label => label.classList.remove("highlight-text"));
        if (elements.emptyState) elements.emptyState.style.display = "block";
    });

    connect();
})();

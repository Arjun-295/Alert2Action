/**
 * ACOD — Shared Navigation
 * =========================
 * Injects the global navigation bar into the page.
 */

(function() {
    "use strict";

    const navHtml = `
        <nav class="global-nav">
            <div class="nav-brand">
                <span class="nav-logo">🛡️</span>
                <span class="nav-title">ACOD Portal</span>
            </div>
            <div class="nav-links">
                <a href="/" class="nav-link ${window.location.pathname === '/' ? 'active' : ''}">
                    <span class="nav-icon">🏠</span> Dashboard
                </a>
                <a href="/command" class="nav-link ${window.location.pathname === '/command' ? 'active' : ''}">
                    <span class="nav-icon">🚨</span> Command Center
                </a>
                <a href="/registry" class="nav-link ${window.location.pathname === '/registry' ? 'active' : ''}">
                    <span class="nav-icon">📁</span> Device Registry
                </a>
                <a href="/history" class="nav-link ${window.location.pathname === '/history' ? 'active' : ''}">
                    <span class="nav-icon">📜</span> Incident History
                </a>
            </div>
            <div class="nav-user">
                <span class="user-role">Security Director</span>
                <div class="user-avatar">SD</div>
            </div>
        </nav>
    `;

    const navStyles = `
        .global-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 2rem;
            height: 64px;
            background: rgba(11, 14, 23, 0.8);
            backdrop-filter: blur(20px);
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            position: sticky;
            top: 0;
            z-index: 1000;
        }
        .nav-brand { display: flex; align-items: center; gap: 0.75rem; }
        .nav-logo { font-size: 1.5rem; }
        .nav-title { 
            font-weight: 800; 
            letter-spacing: 0.05em; 
            text-transform: uppercase;
            font-size: 0.9rem;
            background: linear-gradient(135deg, #6366f1, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .nav-links { display: flex; gap: 0.5rem; }
        .nav-link {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            color: #94a3b8;
            text-decoration: none;
            font-size: 0.85rem;
            font-weight: 600;
            transition: all 0.2s;
        }
        .nav-link:hover { color: #f1f5f9; background: rgba(255,255,255,0.05); }
        .nav-link.active { color: #fff; background: rgba(99, 102, 241, 0.15); border: 1px solid rgba(99, 102, 241, 0.2); }
        .nav-icon { font-size: 1rem; }
        .nav-user { display: flex; align-items: center; gap: 1rem; }
        .user-role { font-size: 0.7rem; color: #64748b; text-transform: uppercase; font-weight: 700; }
        .user-avatar {
            width: 32px;
            height: 32px;
            background: #6366f1;
            color: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.75rem;
            font-weight: 800;
        }
    `;

    // Inject styles
    const styleSheet = document.createElement("style");
    styleSheet.innerText = navStyles;
    document.head.appendChild(styleSheet);

    // Inject nav
    document.addEventListener("DOMContentLoaded", () => {
        const header = document.querySelector("header");
        if (header) {
            header.innerHTML = navHtml;
            header.style.padding = "0"; // Override old padding
        }
    });

})();

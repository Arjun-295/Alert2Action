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
            padding: 1rem 2rem;
            background: transparent;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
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
        .nav-links { display: flex; gap: 1.5rem; }
        .nav-link {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            color: #475569;
            text-decoration: none;
            font-size: 0.85rem;
            font-weight: 600;
            transition: all 0.2s;
        }
        .nav-link:hover { color: #0f172a; background: rgba(0,0,0,0.04); }
        .nav-link.active { color: #4f46e5; background: rgba(79, 70, 229, 0.1); border: 1px solid rgba(79, 70, 229, 0.2); }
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

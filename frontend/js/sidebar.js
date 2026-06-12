/**
 * ARIC 360 – Shared Sidebar Component
 * Injects sidebar into every page and handles auth guard.
 */

const SIDEBAR_LINKS = [
    { group: 'HOME', items: [
        { id: 'dashboard',    icon: '⊞', label: 'Command Center',    href: 'dashboard.html' },
    ]},
    { group: 'MONITORING', items: [
        { id: 'regulatory',   icon: '📡', label: 'Regulatory Intel',  href: 'regulatory.html' },
        { id: 'circular-watch', icon: '👁', label: 'Circular Watch',  href: 'circular-watch.html' },
        { id: 'change-alerts', icon: '🔔', label: 'Change Alerts',    href: 'change-alerts.html' },
        { id: 'diff-tracker', icon: '🔀', label: 'Diff Tracker',      href: 'diff-tracker.html' },
        { id: 'conflicts',    icon: '⚡', label: 'Conflicts',          href: 'conflicts.html' },
    ]},
    { group: 'COMPLIANCE', items: [
        { id: 'upload-circular', icon: '📤', label: 'Upload Circular', href: 'upload-circular.html' },
        { id: 'process-files', icon: '⚙', label: 'Process Files',     href: 'process-files.html' },
        { id: 'maps',         icon: '📋', label: 'MAPs Dashboard',     href: 'maps.html' },
        { id: 'my-tasks',     icon: '✅', label: 'My Tasks',           href: 'my-tasks.html' },
        { id: 'evidence-hub', icon: '📁', label: 'Evidence Hub',       href: 'evidence-hub.html' },
        { id: 'validation',   icon: '🤖', label: 'Validation Results', href: 'validation.html' },
    ]},
    { group: 'RISK', items: [
        { id: 'risk-heatmap', icon: '🌡', label: 'Risk Heatmap',       href: 'risk-heatmap.html' },
        { id: 'penalty-risk', icon: '💰', label: 'Penalty Risk',        href: 'penalty-risk.html' },
        { id: 'branch-compliance', icon: '🏦', label: 'Branch Compliance', href: 'branch-compliance.html' },
    ]},
    { group: 'REPORTS', items: [
        { id: 'analytics',    icon: '📊', label: 'Analytics',           href: 'analytics.html' },
        { id: 'compliance-reports', icon: '📑', label: 'Reports',       href: 'compliance-reports.html' },
        { id: 'audit-pack',   icon: '🗂', label: 'Audit Pack (PDF)',    href: 'audit-pack.html' },
    ]},
    { group: 'ADMIN', items: [
        { id: 'departments',  icon: '🏛', label: 'Departments',          href: 'departments.html' },
        { id: 'users-roles',  icon: '👥', label: 'Users & Roles',        href: 'users-roles.html' },
        { id: 'settings',     icon: '⚙', label: 'Settings',              href: 'settings.html' },
    ]},
];

function renderSidebar() {
    const currentPage = document.body.getAttribute('data-page') || '';
    const user = JSON.parse(localStorage.getItem('aric_user') || '{"full_name":"Admin User","role":"admin","email":"admin@abcbank.com"}');

    let groupsHtml = '';
    for (const group of SIDEBAR_LINKS) {
        // Role-based: auditors can't see admin section
        if (group.group === 'ADMIN' && user.role === 'auditor') continue;

        groupsHtml += `<div class="sidebar-group-label">${group.group}</div>`;
        for (const item of group.items) {
            const active = currentPage === item.id ? 'active' : '';
            // Determine badges or indicators
            let badgeHtml = '';
            if (item.id === 'maps') badgeHtml = '<span class="nav-badge">412</span>';
            if (item.id === 'my-tasks') badgeHtml = '<span class="nav-badge" style="background:rgba(34,197,94,0.2);color:#4ade80;">12</span>';
            if (item.id === 'conflicts') badgeHtml = '<span class="nav-badge" style="background:rgba(239,68,68,0.2);color:#f87171;">3</span>';
            if (item.id === 'compliance-reports') badgeHtml = '<span class="nav-badge" style="background:linear-gradient(90deg,#3b82f6,#6366f1);color:white;border-radius:4px;">New</span>';

            groupsHtml += `
            <a href="${item.href}" class="sidebar-link ${active}" id="nav-${item.id}">
                <span class="sidebar-icon">${item.icon}</span>
                <span>${item.label}</span>
                ${badgeHtml}
            </a>`;
        }
    }

    const sidebarHtml = `
    <div class="sidebar-logo">
        <img src="img/logo.png" alt="ARIC 360" onerror="this.style.display='none';this.nextSibling.style.display='flex'" style="width:36px;height:36px;border-radius:8px;object-fit:cover;" />
        <div style="display:none;width:36px;height:36px;background:linear-gradient(135deg,#1d4ed8,#6366f1);border-radius:8px;align-items:center;justify-content:center;font-weight:900;font-size:1rem;color:white;flex-shrink:0;">A</div>
        <div style="line-height:1.2;">
            <div style="font-size:0.95rem;font-weight:800;color:white;letter-spacing:-0.02em;">ARIC 360</div>
            <div style="font-size:0.55rem;color:#4b89c8;font-weight:500;letter-spacing:.04em;text-transform:uppercase;">Agentic Regulatory Intel</div>
        </div>
    </div>
    <nav class="sidebar-nav">${groupsHtml}</nav>
    <div class="sidebar-user" onclick="logout()" title="Click to Logout">
        <div class="user-avatar">${(user.full_name || 'A')[0].toUpperCase()}</div>
        <div style="flex:1;min-width:0;line-height:1.2;">
            <div style="font-size:0.78rem;font-weight:600;color:white;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${user.full_name || 'Arun Kumar'}</div>
            <div style="font-size:0.65rem;color:#4b89c8;text-transform:uppercase;font-weight:500;">${user.role === 'cco' ? 'Chief Compliance Officer' : user.role === 'admin' ? 'Administrator' : user.role === 'reviewer' ? 'Department Reviewer' : 'Auditor'}</div>
            <div style="font-size:0.6rem;color:#64748b;margin-top:1px;letter-spacing:.04em;">ABC BANK</div>
        </div>
        <div style="color:#64748b;font-size:0.65rem;" title="Logout">🚪</div>
    </div>`;

    const sidebarEl = document.getElementById('sidebar');
    if (sidebarEl) sidebarEl.innerHTML = sidebarHtml;
}

function logout() {
    localStorage.removeItem('aric_token');
    localStorage.removeItem('aric_user');
    window.location.href = 'index.html';
}

function checkAuth() {
    const token = localStorage.getItem('aric_token');
    if (!token && window.location.pathname !== '/index.html' && !window.location.pathname.endsWith('index.html')) {
        // Allow viewing without login for demo – comment out next line in production
        // window.location.href = 'index.html';
    }
}

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    renderSidebar();
});

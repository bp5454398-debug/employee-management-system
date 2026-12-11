/* ══════════════════════════════════════════════════════════════
   EMS Pro — Main JavaScript
   Dark mode, sidebar, toasts, charts, counters, modals
   ══════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function () {

    // ─── Dark Mode Toggle ───────────────────────────────────
    const toggle = document.getElementById('darkModeToggle');
    const icon = document.getElementById('darkModeIcon');
    const html = document.documentElement;

    // Restore saved theme
    const savedTheme = localStorage.getItem('ems-theme') || 'light';
    html.setAttribute('data-bs-theme', savedTheme);
    updateIcon(savedTheme);

    if (toggle) {
        toggle.addEventListener('click', function () {
            const current = html.getAttribute('data-bs-theme');
            const next = current === 'dark' ? 'light' : 'dark';
            html.setAttribute('data-bs-theme', next);
            localStorage.setItem('ems-theme', next);
            updateIcon(next);
        });
    }

    function updateIcon(theme) {
        if (!icon) return;
        icon.className = theme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
    }

    // ─── Sidebar Toggle (Mobile) ────────────────────────────
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const openBtn = document.getElementById('sidebarToggleBtn');
    const closeBtn = document.getElementById('sidebarCloseBtn');

    function openSidebar() {
        if (sidebar) sidebar.classList.add('show');
        if (overlay) overlay.classList.add('show');
    }

    function closeSidebar() {
        if (sidebar) sidebar.classList.remove('show');
        if (overlay) overlay.classList.remove('show');
    }

    if (openBtn) openBtn.addEventListener('click', openSidebar);
    if (closeBtn) closeBtn.addEventListener('click', closeSidebar);
    if (overlay) overlay.addEventListener('click', closeSidebar);

    // ─── Toast Auto-Show ────────────────────────────────────
    document.querySelectorAll('.toast').forEach(function (el) {
        const toast = new bootstrap.Toast(el, { delay: 5000 });
        toast.show();
    });

    // ─── Confirm Delete Modal ───────────────────────────────
    // Called by onclick="confirmDelete(url, name)"
    window.confirmDelete = function (url, name) {
        const modal = document.getElementById('confirmDeleteModal');
        const form = document.getElementById('deleteForm');
        const nameEl = document.getElementById('deleteItemName');

        if (form) form.action = url;
        if (nameEl) nameEl.textContent = name;

        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    };

    // ─── Loading Spinner ────────────────────────────────────
    // Show spinner on form submit (except search/filter forms)
    document.querySelectorAll('form[method="POST"]').forEach(function (form) {
        form.addEventListener('submit', function () {
            const spinner = document.getElementById('loading-spinner');
            if (spinner) spinner.classList.remove('d-none');
        });
    });

    // ─── Tooltip Initialization ─────────────────────────────
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.forEach(function (el) {
        new bootstrap.Tooltip(el);
    });

});

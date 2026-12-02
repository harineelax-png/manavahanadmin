/**
 * MANA VAHANAMITRA ADMIN PANEL - CLIENT SCRIPTS
 * Supports: Theme Switching, Sidebar Collapse, Instant Filter/Search, CSV Export, Modals
 */

(function () {
  'use strict';

  // 1. THEME SWITCHER
  const themeToggleBtn = document.getElementById('themeToggleBtn');
  const savedTheme = localStorage.getItem('mv_admin_theme') || 'light';
  document.documentElement.setAttribute('data-theme', savedTheme);

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener('click', () => {
      const currentTheme = document.documentElement.getAttribute('data-theme');
      const nextTheme = currentTheme === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', nextTheme);
      localStorage.setItem('mv_admin_theme', nextTheme);
    });
  }

  // 2. SIDEBAR TOGGLE & PERSISTENCE
  const sidebar = document.getElementById('appSidebar');
  const hamburgerBtn = document.getElementById('hamburgerBtn');
  const sidebarCloseBtn = document.getElementById('sidebarCloseBtn');
  const mobileOverlay = document.getElementById('mobileSidebarOverlay');

  function setMobileSidebarOpen(open) {
    if (!sidebar) return;
    sidebar.classList.toggle('mobile-open', open);
    if (mobileOverlay) mobileOverlay.classList.toggle('show', open);
    if (hamburgerBtn) hamburgerBtn.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('sidebar-open', open);
  }

  // Restore collapsed state on desktop
  const isCollapsed = localStorage.getItem('mv_sidebar_collapsed') === 'true';
  if (isCollapsed && window.innerWidth > 992 && sidebar) {
    sidebar.classList.add('collapsed');
  }
  if (window.innerWidth <= 992 && sidebar) sidebar.classList.remove('collapsed');

  function toggleSidebar() {
    if (!sidebar) return;
    if (window.innerWidth <= 992) {
      setMobileSidebarOpen(!sidebar.classList.contains('mobile-open'));
    } else {
      // Desktop collapse
      sidebar.classList.toggle('collapsed');
      localStorage.setItem('mv_sidebar_collapsed', sidebar.classList.contains('collapsed'));
    }
  }

  if (hamburgerBtn) {
    hamburgerBtn.addEventListener('click', toggleSidebar);
  }

  if (sidebarCloseBtn) {
    sidebarCloseBtn.addEventListener('click', () => setMobileSidebarOpen(false));
  }

  if (mobileOverlay) {
    mobileOverlay.addEventListener('click', () => {
      setMobileSidebarOpen(false);
    });
  }

  if (sidebar) {
    sidebar.querySelectorAll('.nav-item').forEach(link => {
      link.addEventListener('click', () => {
        if (window.innerWidth <= 992) setMobileSidebarOpen(false);
      });
    });
  }

  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && sidebar && sidebar.classList.contains('mobile-open')) {
      setMobileSidebarOpen(false);
      if (hamburgerBtn) hamburgerBtn.focus();
    }
  });

  window.addEventListener('resize', () => {
    if (window.innerWidth > 992) setMobileSidebarOpen(false);
    else if (sidebar) sidebar.classList.remove('collapsed');
  });

  // 3. CLIENT-SIDE SEARCH & FILTER ACROSS ALL TABLES
  const searchInputs = document.querySelectorAll('.search-input');
  searchInputs.forEach(input => {
    input.addEventListener('input', function () {
      filterCurrentTable();
    });
  });

  const filterSelects = document.querySelectorAll('.filter-select');
  filterSelects.forEach(select => {
    select.addEventListener('change', function () {
      filterCurrentTable();
    });
  });

  function getDayString(daysOffset) {
    const d = new Date();
    d.setDate(d.getDate() + daysOffset);
    return d.toISOString().slice(0, 10);
  }

  function filterCurrentTable() {
    const table = document.querySelector('.data-table');
    if (!table) return;

    const searchInput = document.querySelector('.search-input');
    const query = searchInput ? searchInput.value.toLowerCase().trim() : '';

    const filterSelect = document.querySelector('.filter-select');
    const dateFilter = filterSelect ? filterSelect.value : 'all';

    const todayStr = getDayString(0);
    const yestStr = getDayString(-1);
    const tomStr = getDayString(1);

    const rows = table.querySelectorAll('tbody tr:not(.empty-row)');
    let visibleCount = 0;

    rows.forEach(row => {
      const rowText = row.innerText.toLowerCase();
      const rowDate = (row.getAttribute('data-date') || '').slice(0, 10);

      // Search match
      const matchesSearch = !query || rowText.includes(query);

      // Date match
      let matchesDate = true;
      if (dateFilter === 'today') {
        matchesDate = rowDate === todayStr || (!rowDate && rowText.includes(todayStr));
      } else if (dateFilter === 'yesterday') {
        matchesDate = rowDate === yestStr || (!rowDate && rowText.includes(yestStr));
      } else if (dateFilter === 'tomorrow') {
        matchesDate = rowDate === tomStr || (!rowDate && rowText.includes(tomStr));
      } else if (dateFilter === 'active') {
        matchesDate = rowText.includes('active') || rowText.includes('success');
      } else if (dateFilter === 'expired') {
        matchesDate = rowText.includes('expired') || rowText.includes('failed');
      }

      if (matchesSearch && matchesDate) {
        row.style.display = '';
        visibleCount++;
      } else {
        row.style.display = 'none';
      }
    });

    // Handle "no records" message
    let emptyRow = table.querySelector('.empty-row');
    if (visibleCount === 0) {
      if (!emptyRow) {
        emptyRow = document.createElement('tr');
        emptyRow.className = 'empty-row';
        const colSpan = table.querySelectorAll('thead th').length || 8;
        emptyRow.innerHTML = `<td colspan="${colSpan}" style="text-align:center; padding: 36px; color: var(--text-muted);">
          <div style="font-size: 28px; margin-bottom: 8px;">🔍</div>
          <div style="font-weight: 600; font-size: 15px; color: var(--text-primary);">No matching records found</div>
          <div style="font-size: 13px;">Try clearing filters or search terms.</div>
        </td>`;
        table.querySelector('tbody').appendChild(emptyRow);
      }
      emptyRow.style.display = '';
    } else if (emptyRow) {
      emptyRow.style.display = 'none';
    }
  }

  // 4. CSV DOWNLOAD / EXPORT UTILITY
  window.exportTableToCSV = function (tableId, filename) {
    const table = document.getElementById(tableId) || document.querySelector('.data-table');
    if (!table) return;

    let csv = [];
    const rows = table.querySelectorAll('tr');

    rows.forEach(row => {
      if (row.classList.contains('empty-row') || row.style.display === 'none') return;
      const cols = row.querySelectorAll('th, td');
      let rowData = [];
      cols.forEach(col => {
        // Exclude action buttons
        if (col.classList.contains('no-export')) return;
        let text = col.innerText.replace(/"/g, '""').replace(/\r?\n|\r/g, ' ').trim();
        rowData.push(`"${text}"`);
      });
      if (rowData.length > 0) {
        csv.push(rowData.join(','));
      }
    });

    const csvFile = new Blob([csv.join('\n')], { type: 'text/csv;charset=utf-8;' });
    const downloadLink = document.createElement('a');
    downloadLink.download = (filename || 'mana_vahanamitra_export') + '_' + new Date().toISOString().slice(0, 10) + '.csv';
    downloadLink.href = window.URL.createObjectURL(csvFile);
    downloadLink.style.display = 'none';
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
  };

  // Auto-dismiss alerts after 4s
  setTimeout(() => {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
      alert.style.transition = 'opacity 0.4s ease';
      alert.style.opacity = '0';
      setTimeout(() => alert.remove(), 400);
    });
  }, 4000);

  const preloader = document.getElementById('pagePreloader');
  if (preloader) {
    const hidePreloader = () => {
      preloader.classList.add('is-hidden');
      window.setTimeout(() => preloader.remove(), 350);
    };
    if (document.readyState === 'complete') window.setTimeout(hidePreloader, 250);
    else window.addEventListener('load', () => window.setTimeout(hidePreloader, 250), { once: true });
  }

})();

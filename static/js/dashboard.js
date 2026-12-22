document.addEventListener('DOMContentLoaded', () => {
  // Elements - Action Toolbar & Toggles
  const btnOpenManualModal = document.getElementById('btnOpenManualModal');
  const btnToggleScan = document.getElementById('btnToggleScan');
  const paperScanCard = document.getElementById('paperScanCard');
  const btnCloseScanCard = document.getElementById('btnCloseScanCard');
  const btnOpenCodesModal = document.getElementById('btnOpenCodesModal');
  const btnOpenFolder = document.getElementById('btnOpenFolder');
  const desktopDropzone = document.getElementById('desktopDropzone');
  const desktopFileInput = document.getElementById('desktopFileInput');
  const btnRunTestScan = document.getElementById('btnRunTestScan');

  // Stats
  const statTotalScans = document.getElementById('statTotalScans');
  const statCartCount = document.getElementById('statCartCount');
  const statActiveTabName = document.getElementById('statActiveTabName');
  const statActiveTabTotal = document.getElementById('statActiveTabTotal');

  // Cart Tabs Elements
  const cartTabsList = document.getElementById('cartTabsList');
  const currentTabTitle = document.getElementById('currentTabTitle');
  const currentTabCountBadge = document.getElementById('currentTabCountBadge');
  const currentTabTotalTime = document.getElementById('currentTabTotalTime');
  const quickAddCartName = document.getElementById('quickAddCartName');
  const btnQuickAddRow = document.getElementById('btnQuickAddRow');
  const cartTableBody = document.getElementById('cartTableBody');
  const cartFilterSearch = document.getElementById('cartFilterSearch');
  const cartFilterWorker = document.getElementById('cartFilterWorker');
  const cartFilterRange = document.getElementById('cartFilterRange');
  const btnRefreshTabs = document.getElementById('btnRefreshTabs');

  // Team & Trailers Management Elements
  const btnOpenRosterModal = document.getElementById('btnOpenRosterModal');
  const teamTrailersModal = document.getElementById('teamTrailersModal');
  const btnCloseRosterModal = document.getElementById('btnCloseRosterModal');
  const btnCloseRosterModalBottom = document.getElementById('btnCloseRosterModalBottom');
  const tabRosterWorkers = document.getElementById('tabRosterWorkers');
  const tabRosterTrailers = document.getElementById('tabRosterTrailers');
  const paneWorkers = document.getElementById('paneWorkers');
  const paneTrailers = document.getElementById('paneTrailers');
  const inputNewWorkerName = document.getElementById('inputNewWorkerName');
  const btnAddWorkerBtn = document.getElementById('btnAddWorkerBtn');
  const rosterBadgesList = document.getElementById('rosterBadgesList');
  const workerCountBadge = document.getElementById('workerCountBadge');
  const inputNewTrailerName = document.getElementById('inputNewTrailerName');
  const btnAddTrailerBtn = document.getElementById('btnAddTrailerBtn');
  const trailerBadgesList = document.getElementById('trailerBadgesList');
  const trailerCountBadge = document.getElementById('trailerCountBadge');
  const btnQuickAddTrailerTab = document.getElementById('btnQuickAddTrailerTab');

  // Google Sheets Elements
  const googleSheetsBadge = document.getElementById('googleSheetsBadge');
  const googleSheetsBadgeText = document.getElementById('googleSheetsBadgeText');
  const btnOpenGoogleSettings = document.getElementById('btnOpenGoogleSettings');
  const btnConfigureGoogleSheets = document.getElementById('btnConfigureGoogleSheets');
  const googleSheetsBanner = document.getElementById('googleSheetsBanner');
  const gsheetStatusTitle = document.getElementById('gsheetStatusTitle');
  const gsheetStatusSub = document.getElementById('gsheetStatusSub');
  const btnOpenSpreadsheetLink = document.getElementById('btnOpenSpreadsheetLink');
  const btnSyncAllSheets = document.getElementById('btnSyncAllSheets');
  const btnReconnectGoogleBanner = document.getElementById('btnReconnectGoogleBanner');
  const btnCheckGoogleSync = document.getElementById('btnCheckGoogleSync');

  const googleSettingsModal = document.getElementById('googleSettingsModal');
  const btnCloseGoogleModal = document.getElementById('btnCloseGoogleModal');
  const btnCancelGoogleModal = document.getElementById('btnCancelGoogleModal');
  const btnSaveGoogleSettings = document.getElementById('btnSaveGoogleSettings');
  const btnTestGoogleConnection = document.getElementById('btnTestGoogleConnection');
  const settingSheetUrl = document.getElementById('settingSheetUrl');
  const settingSheetTitle = document.getElementById('settingSheetTitle');
  const settingSyncEnabled = document.getElementById('settingSyncEnabled');
  const credsFileInput = document.getElementById('credsFileInput');
  const btnUploadCreds = document.getElementById('btnUploadCreds');
  const credsStatusText = document.getElementById('credsStatusText');
  const googleTestResultBox = document.getElementById('googleTestResultBox');

  // Scan Verification Modal
  const desktopVerifyModal = document.getElementById('desktopVerifyModal');
  const btnCloseModal = document.getElementById('btnCloseModal');
  const btnCancelModal = document.getElementById('btnCancelModal');
  const btnSaveModal = document.getElementById('btnSaveModal');
  const modalImgPreview = document.getElementById('modalImgPreview');
  const modalWorkerName = document.getElementById('modalWorkerName');
  const modalWorkerChips = document.getElementById('modalWorkerChips');
  const modalDate = document.getElementById('modalDate');
  const modalCheckboxBadge = document.getElementById('modalCheckboxBadge');
  const modalRowCountBadge = document.getElementById('modalRowCountBadge');
  const modalRowsTableBody = document.getElementById('modalRowsTableBody');
  const btnAddModalRow = document.getElementById('btnAddModalRow');
  const modalTotalCalculatedHours = document.getElementById('modalTotalCalculatedHours');
  const modalRawText = document.getElementById('modalRawText');
  const taskCodesDatalist = document.getElementById('taskCodesDatalist');
  const workerRosterDatalist = document.getElementById('workerRosterDatalist');
  const cartTabsDatalist = document.getElementById('cartTabsDatalist');

  // Manual Hand-Entry Modal Elements
  const manualEntryModal = document.getElementById('manualEntryModal');
  const btnCloseManualModal = document.getElementById('btnCloseManualModal');
  const btnCancelManualModal = document.getElementById('btnCancelManualModal');
  const btnSaveManualModal = document.getElementById('btnSaveManualModal');
  const manualWorkerName = document.getElementById('manualWorkerName');
  const manualDate = document.getElementById('manualDate');
  const manualDefaultCart = document.getElementById('manualDefaultCart');
  const manualRowsTableBody = document.getElementById('manualRowsTableBody');
  const btnAddManualRow = document.getElementById('btnAddManualRow');
  const manualTotalCalculatedHours = document.getElementById('manualTotalCalculatedHours');
  const manualWorkerChips = document.getElementById('manualWorkerChips');

  // Edit Row Modal Elements
  const editRowModal = document.getElementById('editRowModal');
  const btnCloseEditModal = document.getElementById('btnCloseEditModal');
  const btnCancelEditModal = document.getElementById('btnCancelEditModal');
  const btnSaveEditRow = document.getElementById('btnSaveEditRow');
  const editRowIndex = document.getElementById('editRowIndex');
  const editOriginalCart = document.getElementById('editOriginalCart');
  const editWorkerName = document.getElementById('editWorkerName');
  const editDate = document.getElementById('editDate');
  const editCartSelect = document.getElementById('editCartSelect');
  const editCode = document.getElementById('editCode');
  const editTaskDesc = document.getElementById('editTaskDesc');
  const editCategory = document.getElementById('editCategory');
  const editType = document.getElementById('editType');
  const editTimeIn = document.getElementById('editTimeIn');
  const editTimeOut = document.getElementById('editTimeOut');
  const editDuration = document.getElementById('editDuration');

  // Quick Add Row Modal Elements
  const quickAddRowModal = document.getElementById('quickAddRowModal');
  const btnCloseQuickAddModal = document.getElementById('btnCloseQuickAddModal');
  const btnCancelQuickAddModal = document.getElementById('btnCancelQuickAddModal');
  const btnSaveQuickAddRow = document.getElementById('btnSaveQuickAddRow');
  const quickAddModalCartTitle = document.getElementById('quickAddModalCartTitle');
  const quickAddWorkerName = document.getElementById('quickAddWorkerName');
  const quickAddWorkerChips = document.getElementById('quickAddWorkerChips');
  const quickAddDate = document.getElementById('quickAddDate');
  const quickAddCode = document.getElementById('quickAddCode');
  const quickAddTask = document.getElementById('quickAddTask');
  const quickAddCategory = document.getElementById('quickAddCategory');
  const quickAddType = document.getElementById('quickAddType');
  const quickAddTimeIn = document.getElementById('quickAddTimeIn');
  const quickAddTimeOut = document.getElementById('quickAddTimeOut');
  const quickAddDuration = document.getElementById('quickAddDuration');

  // Task Codes Modal Elements
  const taskCodesModal = document.getElementById('taskCodesModal');
  const btnCloseCodesModal = document.getElementById('btnCloseCodesModal');
  const codesFilterInput = document.getElementById('codesFilterInput');
  const codesTableBody = document.getElementById('codesTableBody');

  // Toast Container
  const toastContainer = document.getElementById('toastContainer');

  // State
  let activeCartTab = "FC127";
  let cachedCartRows = [];
  let cachedAuditLogRows = [];
  let currentDesktopImageName = "";
  let currentDesktopRawText = "";
  let codesDatabase = { mt_codes: [], rt_codes: [], cart_tabs: [], worker_roster: [] };
  let configuredCartTabs = [];
  let activeWorkers = [];

  // ==========================================
  // 1. Initial Load & Code References
  // ==========================================
  initCodes();
  loadGoogleSheetsStatus();
  loadCartSummaries();
  loadCartData(activeCartTab);

  const {
    escapeHtml,
    getTodayFormatted,
    calculateDuration,
    parseSheetDate,
    matchesDateRange,
    showToast,
    confirmDialog,
    promptDialog,
    resetModalImageView,
  } = window.AFCRUtils;

  async function initCodes() {
    try {
      const res = await fetch('/api/codes');
      if (res.ok) {
        codesDatabase = await res.json();
        configuredCartTabs = codesDatabase.cart_tabs || [];
        activeWorkers = codesDatabase.worker_roster || [];
        if (!activeCartTab && configuredCartTabs.length > 0) {
          activeCartTab = configuredCartTabs[0];
        }
        populateCodesDatalist();
        renderCodesTable();
        populateCartSelects();
        renderWorkerChips(activeWorkers);
        renderRosterManager();
      }
    } catch (e) {
      console.warn("Could not load codes database", e);
    }
  }

  function populateCartSelects() {
    const tabs = (configuredCartTabs && configuredCartTabs.length > 0)
      ? configuredCartTabs
      : ["FC127", "FC121", "FC122", "FC123", "FC124", "FC125", "FC126", "FC128", "FC129", "FC130", "Shop"];
    const buildOptions = (selectedVal) => {
      return tabs.map(t => `<option value="${escapeHtml(t)}" ${t === selectedVal ? 'selected' : ''}>${escapeHtml(t)}</option>`).join('');
    };
    if (manualDefaultCart) {
      const cur = manualDefaultCart.value;
      manualDefaultCart.innerHTML = buildOptions(cur || activeCartTab);
    }
    if (editCartSelect) {
      const cur = editCartSelect.value;
      editCartSelect.innerHTML = buildOptions(cur || activeCartTab);
    }
    if (cartTabsDatalist) {
      cartTabsDatalist.innerHTML = tabs.map(t => `<option value="${escapeHtml(t)}"></option>`).join('');
    }
  }

  function renderWorkerChips(workers) {
    if (!workers || workers.length === 0) return;
    const chipsHtml = workers.map(w => `<span class="worker-chip" data-name="${escapeHtml(w)}">${escapeHtml(w)}</span>`).join('');
    if (workerRosterDatalist) {
      workerRosterDatalist.innerHTML = workers.map(w => `<option value="${escapeHtml(w)}"></option>`).join('');
    }
    if (cartFilterWorker) {
      const prevWorker = cartFilterWorker.value;
      cartFilterWorker.innerHTML = `<option value="">All Workers</option>` +
        workers.map(w => `<option value="${escapeHtml(w)}">${escapeHtml(w)}</option>`).join('');
      if (prevWorker && workers.includes(prevWorker)) {
        cartFilterWorker.value = prevWorker;
      }
    }
    if (manualWorkerChips) {
      manualWorkerChips.innerHTML = chipsHtml;
      manualWorkerChips.querySelectorAll('.worker-chip').forEach(chip => {
        chip.addEventListener('click', () => {
          manualWorkerName.value = chip.getAttribute('data-name');
          manualWorkerChips.querySelectorAll('.worker-chip').forEach(c => c.classList.remove('active'));
          chip.classList.add('active');
        });
      });
    }
    if (quickAddWorkerChips) {
      quickAddWorkerChips.innerHTML = chipsHtml;
      quickAddWorkerChips.querySelectorAll('.worker-chip').forEach(chip => {
        chip.addEventListener('click', () => {
          quickAddWorkerName.value = chip.getAttribute('data-name');
          quickAddWorkerChips.querySelectorAll('.worker-chip').forEach(c => c.classList.remove('active'));
          chip.classList.add('active');
        });
      });
    }
    if (modalWorkerChips) {
      modalWorkerChips.innerHTML = chipsHtml;
      modalWorkerChips.querySelectorAll('.worker-chip').forEach(chip => {
        chip.addEventListener('click', () => {
          if (modalWorkerName) modalWorkerName.value = chip.getAttribute('data-name');
          modalWorkerChips.querySelectorAll('.worker-chip').forEach(c => c.classList.remove('active'));
          chip.classList.add('active');
        });
      });
    }
  }

  function populateCodesDatalist() {
    if (!taskCodesDatalist) return;
    taskCodesDatalist.innerHTML = '';
    const allCodes = [...(codesDatabase.mt_codes || []), ...(codesDatabase.rt_codes || [])];
    allCodes.forEach(item => {
      const opt = document.createElement('option');
      opt.value = item.code;
      opt.label = `${item.code} (${item.type}) - ${item.category}: ${item.task}`;
      taskCodesDatalist.appendChild(opt);
    });
  }

  function renderCodesTable(query = '') {
    if (!codesTableBody) return;
    const q = (query || '').toLowerCase().trim();
    const allCodes = [...(codesDatabase.mt_codes || []), ...(codesDatabase.rt_codes || [])];
    const filtered = allCodes.filter(c => {
      if (!q) return true;
      return (c.code || '').toLowerCase().includes(q) ||
        (c.task || '').toLowerCase().includes(q) ||
        (c.category || '').toLowerCase().includes(q) ||
        (c.type || '').toLowerCase().includes(q);
    });

    if (filtered.length === 0) {
      codesTableBody.innerHTML = `<tr><td colspan="4" style="text-align:center; padding: 18px; color: var(--text-tertiary);">No matching codes found.</td></tr>`;
      return;
    }

    codesTableBody.innerHTML = filtered.map(c => `
      <tr>
        <td><strong class="code-pill">${escapeHtml(c.code)}</strong></td>
        <td><span style="font-size:0.8rem; color:var(--text-secondary);">${escapeHtml(c.type)}</span></td>
        <td><strong>${escapeHtml(c.category)}</strong></td>
        <td>${escapeHtml(c.task)}</td>
      </tr>
    `).join('');
  }

  if (codesFilterInput) {
    codesFilterInput.addEventListener('input', () => renderCodesTable(codesFilterInput.value));
  }

  // Toast notifications provided by AFCRUtils.showToast (ui_helpers.js)

  // ==========================================
  // 3. Cart Navigation & Table Rendering
  // ==========================================
  async function loadCartSummaries() {
    try {
      const res = await fetch('/api/carts/summary');
      if (!res.ok) return;
      const data = await res.json();
      const carts = data.carts || [];

      statCartCount.textContent = carts.length;
      let totalAllEntries = 0;
      carts.forEach(c => totalAllEntries += (c.entry_count || 0));
      statTotalScans.textContent = totalAllEntries;

      renderCartTabButtons(carts);
    } catch (e) {
      console.error("Failed to load cart summaries:", e);
    }
  }

  function renderCartTabButtons(carts) {
    const standardTabNames = (configuredCartTabs && configuredCartTabs.length > 0)
      ? [...configuredCartTabs]
      : ["FC127", "FC121", "FC122", "FC123", "FC124", "FC125", "FC126", "FC128", "FC129", "FC130", "Shop"];

    carts.forEach(c => {
      if (!standardTabNames.includes(c.cart_id) && c.cart_id !== "All Audit Log") {
        standardTabNames.push(c.cart_id);
      }
    });

    const cartMap = {};
    carts.forEach(c => cartMap[c.cart_id] = c);

    let html = standardTabNames.map(name => {
      const info = cartMap[name] || { entry_count: 0 };
      const isActive = (name === activeCartTab) ? 'active' : '';
      const countBadge = info.entry_count > 0 ? ` <span style="font-size: 0.72rem; opacity: 0.85;">(${info.entry_count})</span>` : '';
      return `<button class="cart-tab-btn ${isActive}" data-cart="${escapeHtml(name)}">${escapeHtml(name)}${countBadge}</button>`;
    }).join('');

    const isAllActive = activeCartTab === '__ALL__' ? 'active' : '';
    html += `<button class="cart-tab-btn ${isAllActive}" data-cart="__ALL__">All</button>`;

    cartTabsList.innerHTML = html;

    cartTabsList.querySelectorAll('.cart-tab-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const cartId = e.currentTarget.getAttribute('data-cart');
        switchCartTab(cartId);
      });
    });
  }

  function switchCartTab(cartId) {
    activeCartTab = cartId;
    const isAll = (cartId === '__ALL__');

    if (quickAddCartName) quickAddCartName.textContent = isAll ? 'All Carts' : cartId;
    function openQuickAddFromRow(row) {
      openQuickAddModal();
      if (quickAddWorkerName) quickAddWorkerName.value = row.name || '';
      if (quickAddDate) quickAddDate.value = row.date || getTodayFormatted();
      if (quickAddCode) quickAddCode.value = row.code || '';
      if (quickAddTask) quickAddTask.value = row.task || '';
      if (quickAddCategory) quickAddCategory.value = row.category || 'Misc.';
      if (quickAddType) quickAddType.value = row.type || 'Build';
      if (quickAddTimeIn) quickAddTimeIn.value = row.time_out || row.time_in || '08:00 AM';
      if (quickAddTimeOut) quickAddTimeOut.value = '';
      if (quickAddDuration) quickAddDuration.value = '0:00:00';
    }

    if (btnQuickAddRow) {
      btnQuickAddRow.style.display = isAll ? 'none' : 'inline-flex';
    }
    if (btnInitCartMT) {
      btnInitCartMT.style.display = isAll ? 'none' : 'inline-flex';
    }

    if (btnClearCartData) {
      if (isAll) {
        btnClearCartData.innerHTML = `
          <svg xmlns="http://www.w3.org/2000/svg" style="width:14px;height:14px;" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
          Clear All Carts Data
        `;
        btnClearCartData.title = "Delete all task entries across ALL trailer tabs, Excel, and Google Sheets";
      } else {
        btnClearCartData.innerHTML = `
          <svg xmlns="http://www.w3.org/2000/svg" style="width:14px;height:14px;" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
          Clear Cart Data
        `;
        btnClearCartData.title = `Delete all task entries from ${cartId}`;
      }
    }

    cartTabsList.querySelectorAll('.cart-tab-btn').forEach(btn => {
      if (btn.getAttribute('data-cart') === cartId) {
        btn.classList.add('active');
      } else {
        btn.classList.remove('active');
      }
    });

    if (isAll) {
      loadAuditLog();
    } else {
      loadCartData(cartId);
    }
  }

  async function loadCartData(cartId) {
    if (currentTabTitle) currentTabTitle.textContent = `Trailer Number: ${cartId}`;
    if (statActiveTabName) statActiveTabName.textContent = cartId;
    if (quickAddCartName) quickAddCartName.textContent = cartId;

    if (cartTableBody) {
      cartTableBody.innerHTML = `
        <tr>
          <td colspan="10" style="text-align: center; color: var(--text-tertiary); padding: 24px;">
            Loading entries for ${escapeHtml(cartId)}...
          </td>
        </tr>
      `;
    }

    try {
      const res = await fetch(`/api/cart/${encodeURIComponent(cartId)}`);
      const data = await res.json();
      if (!res.ok || !data || data.status !== 'success') {
        if (cartTableBody) {
          cartTableBody.innerHTML = `
            <tr><td colspan="10" style="text-align: center; padding: 20px; color: #dc2626;">Could not load data.</td></tr>
          `;
        }
        return;
      }

      const cart = data.cart || {};
      const totalTime = cart.total_time || "0:00:00";
      if (currentTabTotalTime) currentTabTotalTime.textContent = `Total Time: ${totalTime}`;
      if (statActiveTabTotal) statActiveTabTotal.textContent = `Total: ${totalTime}`;
      cachedCartRows = cart.rows || [];

      renderCartRows(cachedCartRows);
    } catch (e) {
      console.error(e);
      if (cartTableBody) {
        cartTableBody.innerHTML = `<tr><td colspan="10" style="text-align: center;">Error loading trailer entries.</td></tr>`;
      }
    }
  }

  async function loadAuditLog() {
    if (currentTabTitle) currentTabTitle.textContent = "All Food Carts (Global Overview)";
    if (statActiveTabName) statActiveTabName.textContent = "All Carts";
    if (currentTabTotalTime) currentTabTotalTime.textContent = "All Tabs Combined";
    if (cartTableBody) {
      cartTableBody.innerHTML = `<tr><td colspan="10" style="text-align: center; padding: 24px;">Loading entries from all carts...</td></tr>`;
    }

    try {
      const res = await fetch('/api/history');
      const data = await res.json();
      const history = data.history || [];
      cachedAuditLogRows = history;
      renderAuditLogRows(history);
    } catch (e) {
      if (cartTableBody) cartTableBody.innerHTML = `<tr><td colspan="10" style="text-align: center;">Error loading log.</td></tr>`;
    }
  }

  let tableSortKey = '';
  let tableSortDir = 'asc';

  function _getFilterState() {
    return {
      query: (cartFilterSearch && cartFilterSearch.value ? cartFilterSearch.value : '').toLowerCase().trim(),
      worker: (cartFilterWorker && cartFilterWorker.value ? cartFilterWorker.value : '').toLowerCase().trim(),
      range: cartFilterRange ? cartFilterRange.value : '',
    };
  }

  function _hasActiveFilter(f) {
    return Boolean(f.query || f.worker || f.range);
  }

  function _sortRowsList(rows, accessor) {
    if (!tableSortKey) return rows;
    const dir = tableSortDir === 'desc' ? -1 : 1;
    return [...rows].sort((a, b) => {
      const av = accessor(a, tableSortKey) || '';
      const bv = accessor(b, tableSortKey) || '';
      if (tableSortKey === 'date') {
        const da = parseSheetDate(av);
        const db = parseSheetDate(bv);
        if (da && db) return (da.getTime() - db.getTime()) * dir;
      }
      return String(av).localeCompare(String(bv), undefined, { numeric: true, sensitivity: 'base' }) * dir;
    });
  }

  function renderAuditLogRows(rows) {
    if (!rows || rows.length === 0) {
      if (currentTabCountBadge) currentTabCountBadge.textContent = '0 entries';
      cartTableBody.innerHTML = `<tr><td colspan="10" style="text-align: center; padding: 32px 20px; color: var(--text-tertiary);">No entries logged across any cart tabs yet.</td></tr>`;
      return;
    }

    const f = _getFilterState();
    const filteredRaw = rows.filter(r => {
      const wName = (r['Worker Name'] || '').toLowerCase();
      const dateStr = r['Date'] || '';
      if (f.worker && wName !== f.worker) return false;
      if (f.range && !matchesDateRange(dateStr, f.range)) return false;
      if (!f.query) return true;
      return wName.includes(f.query) ||
        (r['Task'] || r['Notes & Descriptions'] || '').toLowerCase().includes(f.query) ||
        (r['Category'] || '').toLowerCase().includes(f.query) ||
        (r['Code'] || r['Job / Task Code'] || '').toLowerCase().includes(f.query) ||
        (r['Cart #'] || r['Trailer Number'] || '').toLowerCase().includes(f.query) ||
        dateStr.toLowerCase().includes(f.query);
    });

    const filtered = _sortRowsList(filteredRaw, (r, key) => {
      const map = {
        name: r['Worker Name'],
        task: r['Task'] || r['Notes & Descriptions'],
        category: r['Category'],
        type: r['Build / Reconditioning'],
        code: r['Code'] || r['Job / Task Code'],
        date: r['Date'],
        time_in: r['Time In'],
        time_out: r['Time Out'],
        task_total: r['Task Total'] || r['Hours Worked'],
      };
      return map[key] || '';
    });

    if (filtered.length === 0) {
      if (currentTabCountBadge) currentTabCountBadge.textContent = `0 of ${rows.length} entries`;
      cartTableBody.innerHTML = `<tr><td colspan="10" style="text-align: center; color: var(--text-tertiary); padding: 20px;">No matching rows found for current filters.</td></tr>`;
      return;
    }

    if (currentTabCountBadge) {
      currentTabCountBadge.textContent = _hasActiveFilter(f) ? `${filtered.length} of ${rows.length} entries` : `${rows.length} entries`;
    }

    cartTableBody.innerHTML = filtered.map(row => {
      const cartName = row['Cart #'] || row['Trailer Number'] || row['Cart'] || 'Shop';
      const totalDisplay = row['Task Total'] || row['Hours Worked'] || '-';
      const subId = row['Submission ID'] || '';
      const workerName = row['Worker Name'] || '';
      const taskName = row['Task'] || row['Notes & Descriptions'] || '';

      return `
        <tr>
          <td style="font-weight: 600; color: var(--text-primary);">${escapeHtml(workerName || '-')}</td>
          <td style="color: #0f172a;">${escapeHtml(taskName || '-')}</td>
          <td><span style="font-size: 0.8rem; background: var(--surface-muted); padding: 2px 6px; border-radius: 4px;">${escapeHtml(row['Category'] || '-')}</span></td>
          <td style="font-size: 0.8rem; color: var(--text-secondary);">${escapeHtml(row['Build / Reconditioning'] || '-')}</td>
          <td><span class="code-pill">${escapeHtml(row['Code'] || row['Job / Task Code'] || '-')}</span></td>
          <td>${escapeHtml(row['Date'] || '-')}</td>
          <td>${escapeHtml(row['Time In'] || '-')}</td>
          <td>${escapeHtml(row['Time Out'] || '-')}</td>
          <td style="text-align: right; font-weight: 700; color: #15803d;">${escapeHtml(totalDisplay)}</td>
          <td style="text-align: right;">
            <div class="action-cell">
              <span class="badge" style="background:#e0e7ff;color:#3730a3;font-weight:700;padding:2px 6px;border-radius:4px;font-size:0.75rem;margin-right:6px;" title="Trailer">${escapeHtml(cartName)}</span>
              <button class="btn-table-action btn-delete-all-row" data-cart="${escapeHtml(cartName)}" data-sub-id="${escapeHtml(subId)}" data-worker="${escapeHtml(workerName)}" data-task="${escapeHtml(taskName)}" title="Delete this entry from ${escapeHtml(cartName)} and all pages">🗑️</button>
            </div>
          </td>
        </tr>
      `;
    }).join('');

    // Attach row delete listener tied across all pages
    cartTableBody.querySelectorAll('.btn-delete-all-row').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        const targetCart = e.currentTarget.getAttribute('data-cart') || 'Shop';
        const subId = e.currentTarget.getAttribute('data-sub-id') || '';
        const workerName = e.currentTarget.getAttribute('data-worker') || '';
        const taskName = e.currentTarget.getAttribute('data-task') || '';

        const ok = await confirmDialog({
          title: `Delete Entry from ${targetCart}?`,
          message: `Worker: ${workerName || 'Unknown'}\nTask: ${taskName || '-'}\nTrailer: ${targetCart}\n\nThis removes the line from ${targetCart}, Google Sheets, and the audit log.`,
          confirmText: 'Delete Entry',
          danger: true,
        });
        if (!ok) return;

        try {
          const payload = {
            name: workerName,
            task: taskName,
            cart_id: targetCart,
            submission_id: subId
          };
          const delRes = await fetch(`/api/cart/${encodeURIComponent(targetCart)}/row/0`, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
          });
          const delData = await delRes.json();
          if (delRes.ok && delData.status === 'success') {
            showToast(`✓ Removed entry from ${targetCart} across all pages!`);
            loadCartSummaries();
            loadAuditLog();
          } else {
            showToast(delData.message || 'Could not delete entry.', 'error');
          }
        } catch (err) {
          showToast('Network error while deleting entry: ' + err.message, 'error');
        }
      });
    });
  }

  function renderCartRows(rows) {
    if (!rows || rows.length === 0) {
      if (currentTabCountBadge) currentTabCountBadge.textContent = '0 entries';
      cartTableBody.innerHTML = `
        <tr>
          <td colspan="10" style="text-align: center; color: var(--text-tertiary); padding: 32px 20px;">
            <div style="font-weight: 600; margin-bottom: 6px; color: var(--brand-navy);">No task records logged for ${escapeHtml(activeCartTab)} yet.</div>
            <div style="font-size: 0.85rem; margin-bottom: 14px;">Use "Enter by Hand" above or click "+ Add First Entry" to log hours into this sheet.</div>
            <button class="btn btn-sm btn-primary" onclick="window.openQuickAddModal()">+ Add First Entry</button>
          </td>
        </tr>
      `;
      return;
    }

    const f = _getFilterState();
    const filteredRaw = rows.filter(r => {
      const wName = (r.name || '').toLowerCase();
      if (f.worker && wName !== f.worker) return false;
      if (f.range && !matchesDateRange(r.date || '', f.range)) return false;
      if (!f.query) return true;
      return wName.includes(f.query) ||
        (r.task || '').toLowerCase().includes(f.query) ||
        (r.category || '').toLowerCase().includes(f.query) ||
        (r.code || '').toLowerCase().includes(f.query) ||
        (r.date || '').toLowerCase().includes(f.query);
    });

    const filtered = _sortRowsList(filteredRaw, (r, key) => r[key] || '');

    if (filtered.length === 0) {
      if (currentTabCountBadge) currentTabCountBadge.textContent = `0 of ${rows.length} entries`;
      cartTableBody.innerHTML = `
        <tr><td colspan="10" style="text-align: center; color: var(--text-tertiary); padding: 20px;">No matching rows found for current filters.</td></tr>
      `;
      return;
    }

    if (currentTabCountBadge) {
      currentTabCountBadge.textContent = _hasActiveFilter(f) ? `${filtered.length} of ${rows.length} entries` : `${rows.length} entries`;
    }

    cartTableBody.innerHTML = filtered.map(r => {
      const totalDisplay = (r.task_total && !r.task_total.startsWith('=') && r.task_total !== '0:00:00')
        ? r.task_total
        : ((r.time_in && r.time_out) ? calculateDuration(r.time_in, r.time_out) : (r.task_total || '-'));

      return `
        <tr>
          <td style="font-weight: 600; color: var(--text-primary);">${escapeHtml(r.name || '-')}</td>
          <td style="color: #0f172a;">${escapeHtml(r.task || '-')}</td>
          <td><span style="font-size: 0.8rem; background: var(--surface-muted); padding: 2px 6px; border-radius: 4px;">${escapeHtml(r.category || '-')}</span></td>
          <td style="font-size: 0.8rem; color: var(--text-secondary);">${escapeHtml(r.type || '-')}</td>
          <td><span class="code-pill">${escapeHtml(r.code || '-')}</span></td>
          <td>${escapeHtml(r.date || '-')}</td>
          <td>${escapeHtml(r.time_in || '-')}</td>
          <td>${escapeHtml(r.time_out || '-')}</td>
          <td style="text-align: right; font-weight: 700; color: #15803d;">${escapeHtml(totalDisplay)}</td>
          <td style="text-align: right;">
            <div class="action-cell">
              <button class="btn-table-action btn-edit-row" data-row-idx="${r.row_idx}" title="Edit this entry">✏️ Edit</button>
              <button class="btn-table-action btn-dup-row" data-row-idx="${r.row_idx}" title="Duplicate as a new entry">⧉</button>
              <button class="btn-table-action btn-delete-row" data-row-idx="${r.row_idx}" title="Delete this entry">🗑️</button>
            </div>
          </td>
        </tr>
      `;
    }).join('');

    // Attach row Edit & Delete listeners
    cartTableBody.querySelectorAll('.btn-edit-row').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const rowIdx = parseInt(e.currentTarget.getAttribute('data-row-idx'));
        const row = cachedCartRows.find(r => r.row_idx === rowIdx);
        if (row) openEditRowModal(row);
      });
    });

    cartTableBody.querySelectorAll('.btn-dup-row').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const rowIdx = parseInt(e.currentTarget.getAttribute('data-row-idx'));
        const row = cachedCartRows.find(r => r.row_idx === rowIdx);
        if (row) openQuickAddFromRow(row);
      });
    });

    cartTableBody.querySelectorAll('.btn-delete-row').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const rowIdx = parseInt(e.currentTarget.getAttribute('data-row-idx'));
        const row = cachedCartRows.find(r => r.row_idx === rowIdx);
        if (row) confirmDeleteRow(row);
      });
    });
  }

  function applyCurrentTableFilters() {
    if (activeCartTab === '__ALL__') {
      renderAuditLogRows(cachedAuditLogRows);
    } else {
      renderCartRows(cachedCartRows);
    }
  }

  if (cartFilterSearch) cartFilterSearch.addEventListener('input', applyCurrentTableFilters);
  if (cartFilterWorker) cartFilterWorker.addEventListener('change', applyCurrentTableFilters);
  if (cartFilterRange) cartFilterRange.addEventListener('change', applyCurrentTableFilters);

  document.querySelectorAll('#cartDataTable th.sortable-th[data-sort]').forEach(th => {
    th.addEventListener('click', () => {
      const key = th.getAttribute('data-sort');
      if (tableSortKey === key) {
        if (tableSortDir === 'asc') tableSortDir = 'desc';
        else { tableSortKey = ''; tableSortDir = 'asc'; }
      } else {
        tableSortKey = key;
        tableSortDir = 'asc';
      }
      document.querySelectorAll('#cartDataTable th.sortable-th').forEach(h => {
        h.classList.remove('sort-asc', 'sort-desc');
        if (tableSortKey && h.getAttribute('data-sort') === tableSortKey) {
          h.classList.add(tableSortDir === 'desc' ? 'sort-desc' : 'sort-asc');
        }
      });
      applyCurrentTableFilters();
    });
  });

  let lastRefreshTime = 0;
  function refreshAllCartTabs(e) {
    if (e && e.preventDefault) e.preventDefault();
    const now = Date.now();
    if (now - lastRefreshTime < 500) return;
    lastRefreshTime = now;

    loadCartSummaries();
    if (activeCartTab === '__ALL__') {
      loadAuditLog();
    } else {
      loadCartData(activeCartTab);
    }
  }
  window.refreshAllCartTabs = refreshAllCartTabs;

  if (btnRefreshTabs) {
    btnRefreshTabs.addEventListener('click', refreshAllCartTabs);
  }

  // ==========================================
  // 4. Edit Row by Hand Logic
  // ==========================================
  function openEditRowModal(row) {
    editRowIndex.value = row.row_idx;
    editOriginalCart.value = activeCartTab;
    editWorkerName.value = row.name || '';
    editDate.value = row.date || getTodayFormatted();
    editCartSelect.value = activeCartTab !== '__ALL__' ? activeCartTab : 'FC127';
    editCode.value = row.code || '';
    editTaskDesc.value = row.task || '';
    editCategory.value = row.category || 'Misc.';
    editType.value = row.type || 'Build';
    editTimeIn.value = row.time_in || '08:00 AM';
    editTimeOut.value = row.time_out || '09:00 AM';
    editDuration.value = row.task_total || calculateDuration(editTimeIn.value, editTimeOut.value);

    editRowModal.classList.remove('hidden');
  }

  function closeEditModal() {
    editRowModal.classList.add('hidden');
  }

  if (btnCloseEditModal) btnCloseEditModal.addEventListener('click', closeEditModal);
  if (btnCancelEditModal) btnCancelEditModal.addEventListener('click', closeEditModal);

  function recalcEditDuration() {
    if (editDuration && editTimeIn && editTimeOut) {
      editDuration.value = calculateDuration(editTimeIn.value, editTimeOut.value);
    }
  }

  if (editTimeIn) {
    editTimeIn.addEventListener('input', recalcEditDuration);
    editTimeIn.addEventListener('change', recalcEditDuration);
  }
  if (editTimeOut) {
    editTimeOut.addEventListener('input', recalcEditDuration);
    editTimeOut.addEventListener('change', recalcEditDuration);
  }

  // Auto-fill on code change in edit modal
  if (editCode) {
    editCode.addEventListener('change', () => {
      const val = editCode.value.trim().toUpperCase();
      const allCodes = [...(codesDatabase.mt_codes || []), ...(codesDatabase.rt_codes || [])];
      const match = allCodes.find(c => c.code.toUpperCase() === val);
      if (match) {
        if (editCategory) editCategory.value = match.category;
        if (editType) editType.value = match.type;
        if (editTaskDesc && (!editTaskDesc.value.trim() || editTaskDesc.value === 'Task')) {
          editTaskDesc.value = match.task;
        }
      }
    });
  }

  if (btnSaveEditRow) {
    btnSaveEditRow.addEventListener('click', async () => {
      const rowIdx = parseInt(editRowIndex.value);
      const origCart = editOriginalCart.value;
      const worker = editWorkerName.value.trim();
      const date = editDate.value.trim();
      const cart = editCartSelect.value;
      const task = editTaskDesc.value.trim();
      const code = editCode.value.trim().toUpperCase();
      const category = editCategory.value.trim();
      const type = editType.value;
      const tin = editTimeIn.value.trim();
      const tout = editTimeOut.value.trim();
      const dur = editDuration.value.trim();

      if (!worker) { showToast('Please enter an employee name.', 'error'); return; }
      if (!task) { showToast('Please enter a task description.', 'error'); return; }
      if (!tin) { showToast('Please enter a Start Time.', 'error'); return; }
      if (!tout) { showToast('Please enter an End Time.', 'error'); return; }

      btnSaveEditRow.disabled = true;
      btnSaveEditRow.textContent = "Saving to Sheets...";

      try {
        const res = await fetch(`/api/cart/${encodeURIComponent(origCart)}/row/${rowIdx}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            name: worker,
            date: date,
            cart_id: cart,
            task: task,
            code: code,
            category: category,
            type: type,
            time_in: tin,
            time_out: tout,
            task_total: dur
          })
        });
        const data = await res.json();
        btnSaveEditRow.disabled = false;
        btnSaveEditRow.textContent = "Save Changes to Sheet";

        if (res.ok && data.status === 'success') {
          closeEditModal();
          showToast(`✓ Updated entry for ${worker} (${task})!`);
          loadCartSummaries();
          loadCartData(cart || activeCartTab);
        } else {
          showToast(data.message || 'Error updating entry.', 'error');
        }
      } catch (e) {
        btnSaveEditRow.disabled = false;
        btnSaveEditRow.textContent = "Save Changes to Sheet";
        showToast('Network error updating entry.', 'error');
      }
    });
  }

  async function confirmDeleteRow(row) {
    const ok = await confirmDialog({
      title: 'Delete Task Entry?',
      message: `Worker: ${row.name || 'Unknown'}\nTask: ${row.task || '-'}\nTime: ${row.time_in || ''} - ${row.time_out || ''}\n\nThis removes the line from ${activeCartTab}, Google Sheets, and the CSV log.`,
      confirmText: 'Delete Entry',
      danger: true,
    });
    if (!ok) return;

    try {
      const res = await fetch(`/api/cart/${encodeURIComponent(activeCartTab)}/row/${row.row_idx}`, {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(row)
      });
      const data = await res.json();
      if (res.ok && data.status === 'success') {
        showToast(`✓ Removed task entry from ${activeCartTab}`);
        loadCartSummaries();
        loadCartData(activeCartTab);
      } else {
        showToast(data.message || 'Could not delete entry.', 'error');
      }
    } catch (e) {
      showToast('Network error while deleting entry: ' + e.message, 'error');
    }
  }

  // Clear all data for current cart selection
  const btnClearCartData = document.getElementById('btnClearCartData');
  if (btnClearCartData) {
    btnClearCartData.addEventListener('click', async () => {
      if (!activeCartTab) return;
      const isAll = (activeCartTab === '__ALL__' || activeCartTab === 'All');
      const label = isAll ? "ALL CARTS (Every trailer page & Google Sheets)" : `trailer tab "${activeCartTab}"`;
      const confirmed = await confirmDialog({
        title: `Clear ${isAll ? 'ALL Cart Tabs' : activeCartTab}?`,
        message: `Delete all logged tasks and hours in ${label} across Google Sheets and the local CSV audit log?\n\nTab headers will remain clean and ready for new entries.`,
        confirmText: isAll ? 'Clear All Carts' : `Clear ${activeCartTab}`,
        danger: true,
      });
      if (!confirmed) return;

      btnClearCartData.disabled = true;
      btnClearCartData.textContent = 'Clearing...';

      try {
        const resp = await fetch(`/api/cart/${encodeURIComponent(activeCartTab)}/clear`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' }
        });
        const data = await resp.json();
        if (resp.ok && data.status === 'success') {
          showToast(isAll ? "✓ Cleared all entries across ALL cart tabs!" : `✓ Cleared all entries for ${activeCartTab}`);
          loadCartSummaries();
          if (isAll) {
            loadAuditLog();
          } else {
            loadCartData(activeCartTab);
          }
        } else {
          showToast('Failed to clear cart data: ' + (data.message || 'Unknown error'), 'error');
        }
      } catch (err) {
        showToast('Network error: ' + err.message, 'error');
      } finally {
        btnClearCartData.disabled = false;
        switchCartTab(activeCartTab);
      }
    });
  }

  // ==========================================
  // 5. Quick Add Single Row Modal
  // ==========================================
  let lastQuickAddOpenTime = 0;
  function openQuickAddModal(e) {
    if (e && e.preventDefault) e.preventDefault();
    const now = Date.now();
    if (now - lastQuickAddOpenTime < 300) return;
    lastQuickAddOpenTime = now;

    const targetCart = activeCartTab !== '__ALL__' ? activeCartTab : (configuredCartTabs[0] || 'FC127');
    if (quickAddModalCartTitle) quickAddModalCartTitle.textContent = targetCart;
    if (quickAddDate) quickAddDate.value = getTodayFormatted();
    if (quickAddWorkerName) quickAddWorkerName.value = '';
    if (quickAddCode) quickAddCode.value = '';
    if (quickAddTask) quickAddTask.value = '';
    if (quickAddCategory) quickAddCategory.value = 'Misc.';
    if (quickAddType) quickAddType.value = 'Build';
    if (quickAddTimeIn) quickAddTimeIn.value = '08:00 AM';
    if (quickAddTimeOut) quickAddTimeOut.value = '10:00 AM';
    if (quickAddDuration) quickAddDuration.value = '2:00:00';
    if (quickAddRowModal) quickAddRowModal.classList.remove('hidden');
  }
  window.openQuickAddModal = openQuickAddModal;

  function openQuickAddFromRow(row) {
    openQuickAddModal();
    if (quickAddWorkerName) quickAddWorkerName.value = row.name || '';
    if (quickAddDate) quickAddDate.value = row.date || getTodayFormatted();
    if (quickAddCode) quickAddCode.value = row.code || '';
    if (quickAddTask) quickAddTask.value = row.task || '';
    if (quickAddCategory) quickAddCategory.value = row.category || 'Misc.';
    if (quickAddType) quickAddType.value = row.type || 'Build';
    if (quickAddTimeIn) quickAddTimeIn.value = row.time_out || row.time_in || '08:00 AM';
    if (quickAddTimeOut) quickAddTimeOut.value = '';
    if (quickAddDuration) quickAddDuration.value = '0:00:00';
  }

  if (btnQuickAddRow) {
    btnQuickAddRow.addEventListener('click', openQuickAddModal);
  }

  function closeQuickAddModal() {
    if (quickAddRowModal) quickAddRowModal.classList.add('hidden');
  }
  window.closeQuickAddModal = closeQuickAddModal;

  if (btnCloseQuickAddModal) btnCloseQuickAddModal.addEventListener('click', closeQuickAddModal);
  if (btnCancelQuickAddModal) btnCancelQuickAddModal.addEventListener('click', closeQuickAddModal);

  function recalcQuickAddDuration() {
    if (quickAddDuration && quickAddTimeIn && quickAddTimeOut) {
      quickAddDuration.value = calculateDuration(quickAddTimeIn.value, quickAddTimeOut.value);
    }
  }
  if (quickAddTimeIn) quickAddTimeIn.addEventListener('input', recalcQuickAddDuration);
  if (quickAddTimeOut) quickAddTimeOut.addEventListener('input', recalcQuickAddDuration);

  if (quickAddCode) {
    quickAddCode.addEventListener('change', () => {
      const val = quickAddCode.value.trim().toUpperCase();
      const allCodes = [...(codesDatabase.mt_codes || []), ...(codesDatabase.rt_codes || [])];
      const match = allCodes.find(c => c.code.toUpperCase() === val);
      if (match) {
        if (quickAddCategory) quickAddCategory.value = match.category;
        if (quickAddType) quickAddType.value = match.type;
        if (quickAddTask && !quickAddTask.value.trim()) quickAddTask.value = match.task;
      }
    });
  }

  // Worker chips for quick add
  if (quickAddWorkerChips) {
    quickAddWorkerChips.querySelectorAll('.worker-chip').forEach(chip => {
      chip.addEventListener('click', () => {
        if (quickAddWorkerName) quickAddWorkerName.value = chip.getAttribute('data-name');
        quickAddWorkerChips.querySelectorAll('.worker-chip').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
      });
    });
  }

  if (btnSaveQuickAddRow) {
    btnSaveQuickAddRow.addEventListener('click', async () => {
      const targetCart = activeCartTab !== '__ALL__' ? activeCartTab : 'FC127';
      const worker = quickAddWorkerName.value.trim();
      const task = quickAddTask.value.trim();
      const tin = quickAddTimeIn.value.trim();
      const tout = quickAddTimeOut.value.trim();

      if (!worker) { showToast('Please enter an employee name.', 'error'); return; }
      if (!task) { showToast('Please enter a task description.', 'error'); return; }
      if (!tin) { showToast('Please enter a Start Time.', 'error'); return; }
      if (!tout) { showToast('Please enter an End Time.', 'error'); return; }

      btnSaveQuickAddRow.disabled = true;
      btnSaveQuickAddRow.textContent = "Adding...";

      try {
        const res = await fetch(`/api/cart/${encodeURIComponent(targetCart)}/row`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            worker_name: worker,
            date: quickAddDate.value.trim(),
            task: task,
            code: quickAddCode.value.trim().toUpperCase(),
            category: quickAddCategory.value.trim(),
            type: quickAddType.value,
            time_in: tin,
            time_out: tout,
            duration: quickAddDuration.value.trim()
          })
        });
        const data = await res.json();
        btnSaveQuickAddRow.disabled = false;
        btnSaveQuickAddRow.textContent = "Add to Sheet & Sync";

        if (res.ok && data.status === 'success') {
          closeQuickAddModal();
          showToast(`✓ Added task for ${worker} to ${targetCart}!`);
          loadCartSummaries();
          loadCartData(targetCart);
        } else {
          showToast(data.message || 'Could not add entry.', 'error');
        }
      } catch (e) {
        btnSaveQuickAddRow.disabled = false;
        btnSaveQuickAddRow.textContent = "Add to Sheet & Sync";
        showToast('Network error adding entry.', 'error');
      }
    });
  }

  // ==========================================
  // 6. Manual Timesheet Hand-Entry Flow
  // ==========================================
  let lastManualOpenTime = 0;
  function openManualModal(e) {
    if (e && e.preventDefault) e.preventDefault();
    const now = Date.now();
    if (now - lastManualOpenTime < 300) return;
    lastManualOpenTime = now;

    if (manualDate) manualDate.value = getTodayFormatted();
    if (manualWorkerName) manualWorkerName.value = '';
    if (manualDefaultCart) {
      manualDefaultCart.value = activeCartTab !== '__ALL__' ? activeCartTab : (configuredCartTabs[0] || 'FC127');
    }
    if (manualRowsTableBody) {
      manualRowsTableBody.innerHTML = '';
      addManualRowItem({ task: '', code: 'S6', category: 'Shell', type: 'Build', time_in: '08:00 AM', time_out: '10:00 AM' });
      addManualRowItem({ task: '', code: 'F2', category: 'Frame', type: 'Build', time_in: '10:00 AM', time_out: '12:00 PM' });
      addManualRowItem({ task: '', code: 'H1', category: 'Hood', type: 'Build', time_in: '12:30 PM', time_out: '04:30 PM' });
    }
    recalcManualTotal();
    if (manualEntryModal) manualEntryModal.classList.remove('hidden');
  }
  window.openManualModal = openManualModal;

  if (btnOpenManualModal) {
    btnOpenManualModal.addEventListener('click', openManualModal);
  }

  function closeManualModal() {
    if (manualEntryModal) manualEntryModal.classList.add('hidden');
  }
  window.closeManualModal = closeManualModal;

  if (btnCloseManualModal) btnCloseManualModal.addEventListener('click', closeManualModal);
  if (btnCancelManualModal) btnCancelManualModal.addEventListener('click', closeManualModal);

  // Worker chips for manual modal
  if (manualWorkerChips) {
    manualWorkerChips.querySelectorAll('.worker-chip').forEach(chip => {
      chip.addEventListener('click', () => {
        if (manualWorkerName) manualWorkerName.value = chip.getAttribute('data-name');
        manualWorkerChips.querySelectorAll('.worker-chip').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
      });
    });
  }

  if (btnAddManualRow) {
    btnAddManualRow.addEventListener('click', () => {
      const allRows = manualRowsTableBody ? manualRowsTableBody.querySelectorAll('.manual-task-row') : [];
      let nextStart = "08:00 AM";
      if (allRows && allRows.length > 0) {
        const lastRow = allRows[allRows.length - 1];
        const lastToutEl = lastRow ? lastRow.querySelector('.row-timeout') : null;
        if (lastToutEl && lastToutEl.value && lastToutEl.value.trim()) {
          nextStart = lastToutEl.value.trim();
        }
      }

      addManualRowItem({
        task: '',
        code: '',
        category: 'Misc.',
        type: 'Build',
        time_in: nextStart,
        time_out: '',
        duration: '0:00:00',
        cart_id: (manualDefaultCart ? manualDefaultCart.value : '') || 'FC127'
      });
      recalcManualTotal();
    });
  }

  function addManualRowItem(r = {}) {
    const tr = document.createElement('tr');
    tr.className = 'manual-task-row';

    const defaultCart = r.cart_id || (manualDefaultCart ? manualDefaultCart.value : '') || 'FC127';
    const defaultType = r.type || 'Build';
    const initialDur = (r.time_in && r.time_out) ? calculateDuration(r.time_in, r.time_out) : (r.duration || '0:00:00');
    const initialDate = r.date || (manualDate ? manualDate.value : '') || getTodayFormatted();

    tr.innerHTML = `
      <td><input type="text" class="row-input-compact row-task" value="${escapeHtml(r.task || '')}" placeholder="Task description"></td>
      <td><input type="text" list="taskCodesDatalist" class="row-input-compact row-code" value="${escapeHtml(r.code || '')}" placeholder="e.g. S6" style="text-transform: uppercase;"></td>
      <td><input type="text" class="row-input-compact row-category" value="${escapeHtml(r.category || 'Misc.')}"></td>
      <td>
        <select class="row-input-compact row-type">
          <option value="Build" ${defaultType === 'Build' ? 'selected' : ''}>Build</option>
          <option value="Reconditioning" ${defaultType === 'Reconditioning' ? 'selected' : ''}>Reconditioning</option>
        </select>
      </td>
      <td><input type="text" class="row-input-compact row-date" value="${escapeHtml(initialDate)}" placeholder="MM/DD/YYYY"></td>
      <td><input type="text" class="row-input-compact row-timein" value="${escapeHtml(r.time_in || '08:00 AM')}" placeholder="e.g. 8:00 AM"></td>
      <td><input type="text" class="row-input-compact row-timeout" value="${escapeHtml(r.time_out || '')}" placeholder="e.g. 12:00 PM"></td>
      <td><input type="text" class="row-input-compact row-duration" value="${escapeHtml(initialDur)}" readonly style="font-weight: 700; color: #047857; background: #f0fdf4; cursor: default;"></td>
      <td><input type="text" list="cartTabsDatalist" class="row-input-compact row-cart" value="${escapeHtml(defaultCart)}" style="font-weight: 600;"></td>
      <td style="text-align: center; white-space: nowrap;">
        <button type="button" class="btn-table-action btn-dup-row btn-dup-modal-row" title="Duplicate row below" style="margin-right: 2px;">⧉</button>
        <button type="button" class="btn-remove-row" title="Delete Row">&times;</button>
      </td>
    `;

    const codeInput = tr.querySelector('.row-code');
    if (codeInput) {
      codeInput.addEventListener('change', () => {
        const val = codeInput.value.trim().toUpperCase();
        const allCodes = [...(codesDatabase.mt_codes || []), ...(codesDatabase.rt_codes || [])];
        const match = allCodes.find(c => c.code.toUpperCase() === val);
        if (match) {
          const cat = tr.querySelector('.row-category');
          if (cat) cat.value = match.category;
          const typ = tr.querySelector('.row-type');
          if (typ) typ.value = match.type;
          const taskInput = tr.querySelector('.row-task');
          if (taskInput && (!taskInput.value.trim() || taskInput.value === 'Task')) {
            taskInput.value = match.task;
          }
        }
      });
    }

    const timeInInput = tr.querySelector('.row-timein');
    const timeOutInput = tr.querySelector('.row-timeout');
    const durationInput = tr.querySelector('.row-duration');

    function updateRowDuration() {
      const allRows = manualRowsTableBody ? Array.from(manualRowsTableBody.querySelectorAll('.manual-task-row')) : [];
      const thisIdx = allRows.indexOf(tr);
      if (thisIdx > 0 && timeInInput && timeInInput.value.trim()) {
        const prevRow = allRows[thisIdx - 1];
        const prevTout = prevRow ? prevRow.querySelector('.row-timeout') : null;
        if (prevTout && !prevTout.value.trim()) {
          prevTout.value = timeInInput.value.trim();
          const prevTin = prevRow.querySelector('.row-timein');
          const prevDur = prevRow.querySelector('.row-duration');
          if (prevTin && prevDur) {
            prevDur.value = calculateDuration(prevTin.value, prevTout.value);
          }
        }
      }

      if (durationInput && timeInInput && timeOutInput) {
        durationInput.value = calculateDuration(timeInInput.value, timeOutInput.value);
        if (durationInput.value === '0:00:00') {
          tr.classList.add('row-needs-review');
        } else {
          tr.classList.remove('row-needs-review');
        }
      }
      recalcManualTotal();
    }

    if (timeInInput) {
      timeInInput.addEventListener('input', updateRowDuration);
      timeInInput.addEventListener('change', updateRowDuration);
    }
    if (timeOutInput) {
      timeOutInput.addEventListener('input', updateRowDuration);
      timeOutInput.addEventListener('change', updateRowDuration);
    }

    const dupBtn = tr.querySelector('.btn-dup-modal-row');
    if (dupBtn) {
      dupBtn.addEventListener('click', () => {
        const curTask = (tr.querySelector('.row-task') || {}).value || '';
        const curCode = (tr.querySelector('.row-code') || {}).value || '';
        const curCat = (tr.querySelector('.row-category') || {}).value || 'Misc.';
        const curType = (tr.querySelector('.row-type') || {}).value || 'Build';
        const curDate = (tr.querySelector('.row-date') || {}).value || getTodayFormatted();
        const curOut = (tr.querySelector('.row-timeout') || {}).value || '';
        const curCart = (tr.querySelector('.row-cart') || {}).value || 'FC127';
        const cloneSeed = {
          page: rowPage,
          task: curTask,
          code: curCode,
          category: curCat,
          type: curType,
          date: curDate,
          time_in: curOut || ((tr.querySelector('.row-timein') || {}).value || '08:00 AM'),
          time_out: '',
          duration: '0:00:00',
          cart_id: curCart,
        };
        const prevCount = modalRowsTableBody ? modalRowsTableBody.children.length : 0;
        addModalRowToTable(cloneSeed);
        if (modalRowsTableBody && modalRowsTableBody.children.length > prevCount) {
          const newTr = modalRowsTableBody.lastElementChild;
          if (newTr && tr.nextSibling !== newTr) {
            modalRowsTableBody.insertBefore(newTr, tr.nextSibling);
          }
          const toutFocus = newTr ? newTr.querySelector('.row-timeout') : null;
          if (toutFocus) toutFocus.focus();
        }
        recalcModalTotal();
      });
    }

    const removeBtn = tr.querySelector('.btn-remove-row');
    if (removeBtn) {
      removeBtn.addEventListener('click', () => {
        tr.remove();
        recalcManualTotal();
      });
    }

    if (manualRowsTableBody) {
      manualRowsTableBody.appendChild(tr);
    }
  }

  function recalcManualTotal() {
    let totalMinutes = 0;
    const durInputs = manualRowsTableBody ? manualRowsTableBody.querySelectorAll('.row-duration') : [];
    durInputs.forEach(input => {
      const parts = input.value.split(':');
      if (parts.length >= 2) {
        const hrs = parseInt(parts[0]) || 0;
        const mins = parseInt(parts[1]) || 0;
        totalMinutes += (hrs * 60) + mins;
      }
    });

    const h = Math.floor(totalMinutes / 60);
    const m = totalMinutes % 60;
    if (manualTotalCalculatedHours) {
      manualTotalCalculatedHours.textContent = `${h}:${String(m).padStart(2, '0')}:00`;
    }
  }

  if (btnSaveManualModal) {
    btnSaveManualModal.addEventListener('click', async () => {
      const rows = [];
      const trs = manualRowsTableBody ? manualRowsTableBody.querySelectorAll('.manual-task-row') : [];
      const worker = manualWorkerName ? manualWorkerName.value.trim() : '';
      if (!worker) {
        showToast('Please enter or select a Worker Name.', 'error');
        if (manualWorkerName && typeof manualWorkerName.focus === 'function') {
          manualWorkerName.focus();
        }
        return;
      }
      const dateVal = (manualDate && manualDate.value.trim()) || getTodayFormatted();
      let hasValidationError = false;
      let errorMsg = '';

      trs.forEach((tr, idx) => {
        const taskEl = tr.querySelector('.row-task');
        const codeEl = tr.querySelector('.row-code');
        const catEl = tr.querySelector('.row-category');
        const typeEl = tr.querySelector('.row-type');
        const tinEl = tr.querySelector('.row-timein');
        const toutEl = tr.querySelector('.row-timeout');
        const durEl = tr.querySelector('.row-duration');
        const cartEl = tr.querySelector('.row-cart');
        const dateEl = tr.querySelector('.row-date');

        const taskVal = taskEl ? taskEl.value.trim() : '';
        const codeVal = codeEl ? codeEl.value.trim().toUpperCase() : '';
        const catVal = catEl ? catEl.value.trim() : 'Misc.';
        const typeVal = typeEl ? typeEl.value : 'Build';
        const tinVal = tinEl ? tinEl.value.trim() : '';
        const toutVal = toutEl ? toutEl.value.trim() : '';
        const durVal = durEl ? durEl.value.trim() : '0:00:00';
        const cartVal = (cartEl && cartEl.value.trim()) || (manualDefaultCart ? manualDefaultCart.value : '') || 'FC127';
        const rowDateVal = (dateEl && dateEl.value.trim()) || dateVal;

        if (!taskVal && !tinVal && !toutVal) return;

        if (!tinVal) {
          hasValidationError = true;
          errorMsg = `Task row #${idx + 1} is missing a Start Time.`;
          if (tinEl && typeof tinEl.focus === 'function') tinEl.focus();
          return;
        }
        if (!toutVal) {
          hasValidationError = true;
          errorMsg = `Task row #${idx + 1} is missing an End Time.`;
          if (toutEl && typeof toutEl.focus === 'function') toutEl.focus();
          return;
        }

        rows.push({
          task: taskVal || 'General Work',
          code: codeVal,
          category: catVal || 'Misc.',
          type: typeVal,
          time_in: tinVal,
          time_out: toutVal,
          duration: durVal || '0:00:00',
          cart_id: cartVal,
          date: rowDateVal
        });
      });

      if (hasValidationError) {
        showToast(errorMsg, 'error');
        return;
      }

      if (rows.length === 0) {
        showToast('Please enter at least one task row before saving.', 'error');
        return;
      }

      const payload = {
        source: "Manager Hand Input",
        worker_name: worker,
        date: dateVal,
        rows: rows
      };

      btnSaveManualModal.disabled = true;
      btnSaveManualModal.textContent = "Saving & Syncing...";

      try {
        const res = await fetch('/api/submit', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const result = await res.json();
        btnSaveManualModal.disabled = false;
        btnSaveManualModal.textContent = "Save & Sync to Google Sheets & CSV";

        if (res.ok && result.status === 'success') {
          closeManualModal();
          const tabsUpdated = (result.tabs_updated || []).join(', ');
          showToast(`✓ Saved ${result.rows_saved} entries to tabs: [${tabsUpdated}]!`);
          loadCartSummaries();
          loadCartData(activeCartTab !== '__ALL__' ? activeCartTab : 'FC127');
          loadGoogleSheetsStatus();
        } else {
          showToast(result.message || 'Error saving timesheet.', 'error');
        }
      } catch (e) {
        btnSaveManualModal.disabled = false;
        btnSaveManualModal.textContent = "Save & Sync to Google Sheets & CSV";
        showToast('Failed to submit timesheet.', 'error');
      }
    });
  }

  // ==========================================
  // 7. Modals: QR Code & Task Codes
  function openCodesModal() {
    renderCodesTable();
    if (taskCodesModal) taskCodesModal.classList.remove('hidden');
  }
  window.openCodesModal = openCodesModal;

  function closeCodesModal() {
    if (taskCodesModal) taskCodesModal.classList.add('hidden');
  }
  window.closeCodesModal = closeCodesModal;

  if (btnOpenCodesModal) btnOpenCodesModal.addEventListener('click', openCodesModal);
  if (btnCloseCodesModal) btnCloseCodesModal.addEventListener('click', closeCodesModal);

  // ==========================================
  // 8. Collapsible Scan Paper Card & OCR
  // ==========================================
  let lastToggleScanTime = 0;
  function toggleScanCard(e) {
    if (e && e.preventDefault) e.preventDefault();
    const now = Date.now();
    if (now - lastToggleScanTime < 300) return;
    lastToggleScanTime = now;

    if (!paperScanCard) return;
    paperScanCard.classList.toggle('hidden');
    if (!paperScanCard.classList.contains('hidden')) {
      paperScanCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }
  window.toggleScanCard = toggleScanCard;

  function closeScanCard(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (paperScanCard) paperScanCard.classList.add('hidden');
  }
  window.closeScanCard = closeScanCard;

  if (btnToggleScan) btnToggleScan.addEventListener('click', toggleScanCard);

  if (btnCloseScanCard) {
    btnCloseScanCard.addEventListener('click', closeScanCard);
  }

  if (desktopDropzone && desktopFileInput) {
    desktopDropzone.addEventListener('click', () => {
      if (desktopDropzone.querySelector('.ocr-loading-card')) return;
      desktopFileInput.click();
    });
  }

  if (desktopDropzone) {
    ['dragenter', 'dragover'].forEach(name => {
      desktopDropzone.addEventListener(name, (e) => {
        e.preventDefault();
        desktopDropzone.classList.add('dragover');
      });
    });

    ['dragleave', 'drop'].forEach(name => {
      desktopDropzone.addEventListener(name, (e) => {
        e.preventDefault();
        desktopDropzone.classList.remove('dragover');
      });
    });

    desktopDropzone.addEventListener('drop', (e) => {
      if (e.dataTransfer && e.dataTransfer.files.length > 0) {
        handleDesktopUpload(e.dataTransfer.files[0]);
      }
    });
  }

  if (desktopFileInput) {
    desktopFileInput.addEventListener('change', (e) => {
      if (e.target.files && e.target.files.length > 0) {
        handleDesktopUpload(e.target.files[0]);
      }
    });
  }

  let modalPageUrls = [];
  let modalCurrentPageIndex = 0;

  let ocrProgressTimer = null;
  let ocrProgressPollTimer = null;

  function formatTimeDisplay(secs) {
    secs = Math.max(0, Math.round(secs));
    if (secs < 60) return `${secs}s`;
    const m = Math.floor(secs / 60);
    const s = secs % 60;
    return s > 0 ? `${m}m ${s}s` : `${m}m`;
  }

  async function getPdfPageCount(file) {
    try {
      const slice = file.slice(0, Math.min(file.size, 2097152));
      const text = await slice.text();
      const countMatch = text.match(/\/Count\s+(\d+)/);
      if (countMatch && countMatch[1]) {
        const c = parseInt(countMatch[1], 10);
        if (c > 0 && c < 500) return c;
      }
      const pageMatches = text.match(/\/Type\s*\/Page\b/g);
      if (pageMatches && pageMatches.length > 0) {
        return pageMatches.length;
      }
    } catch (e) {
      console.warn('Page count check notice:', e);
    }
    return Math.max(1, Math.round(file.size / 180000));
  }

  function startOCRProgress(options = {}) {
    const title = options.title || 'Analyzing Document with Neural OCR...';
    const totalPages = options.totalPages || 1;
    // Calibrated benchmark: ~8s per page with optimized handwriting OCR (~52s for 7 pages)
    const estimatedSecs = options.estimatedSecs || (totalPages > 1 ? Math.max(12, Math.round(totalPages * 8)) : 12);
    const startTime = Date.now();
    let currentServerPercent = 6;
    let currentRemaining = estimatedSecs;

    const stepsHtml = totalPages > 1 ? `
      <div class="ocr-step-item active" id="ocrStep1">
        <span class="ocr-step-dot"></span> 1. PDF Feeder Stack Conversion (${totalPages} Pages)
      </div>
      <div class="ocr-step-item" id="ocrStep2">
        <span class="ocr-step-dot"></span> 2. Neural OCR Across All ${totalPages} Pages (~8s/page)
      </div>
      <div class="ocr-step-item" id="ocrStep3">
        <span class="ocr-step-dot"></span> 3. Worker, Task Codes & Trailer Alignment
      </div>
      <div class="ocr-step-item" id="ocrStep4">
        <span class="ocr-step-dot"></span> 4. Break Deductions & Totals Audit
      </div>
    ` : `
      <div class="ocr-step-item active" id="ocrStep1">
        <span class="ocr-step-dot"></span> 1. Page Segmentation & Rendering
      </div>
      <div class="ocr-step-item" id="ocrStep2">
        <span class="ocr-step-dot"></span> 2. Worker, Cart & Date Alignment
      </div>
      <div class="ocr-step-item" id="ocrStep3">
        <span class="ocr-step-dot"></span> 3. Digit Box & Handwriting OCR
      </div>
      <div class="ocr-step-item" id="ocrStep4">
        <span class="ocr-step-dot"></span> 4. Break / Lunch Checkboxes & Totals
      </div>
    `;

    desktopDropzone.innerHTML = `
      <div class="ocr-loading-card">
        <div class="ocr-loading-header">
          <div class="ocr-spinner"></div>
          <div style="flex: 1;">
            <div class="ocr-loading-title">${title}</div>
            <div class="ocr-loading-phase" id="ocrPhaseText">Phase 1/4: Uploading & converting document...</div>
          </div>
        </div>

        <div class="ocr-progress-track">
          <div class="ocr-progress-fill" id="ocrProgressFill" style="width: 6%;"></div>
        </div>

        <div class="ocr-loading-meta">
          <div class="ocr-time-badge ocr-time-est">
            <span>⏳</span> Est. Remaining: <strong id="ocrSecsRemaining">~${formatTimeDisplay(estimatedSecs)}</strong>
          </div>
          <div class="ocr-time-badge ocr-time-elapsed">
            <span>⏱</span> Elapsed: <strong id="ocrSecsElapsed">0s</strong>
          </div>
          <div class="ocr-pct-badge" id="ocrPctBadge">6%</div>
        </div>

        <div class="ocr-live-steps">
          ${stepsHtml}
        </div>
      </div>
    `;

    if (ocrProgressTimer) clearInterval(ocrProgressTimer);
    if (ocrProgressPollTimer) clearInterval(ocrProgressPollTimer);

    let displayRemaining = estimatedSecs;
    let targetRemaining = estimatedSecs;

    // Single unified stable timer running every 1000ms (prevents timer flashing/jumping)
    ocrProgressTimer = setInterval(() => {
      const elapsed = (Date.now() - startTime) / 1000;
      const fill = document.getElementById('ocrProgressFill');
      const pctBadge = document.getElementById('ocrPctBadge');
      const remEl = document.getElementById('ocrSecsRemaining');
      const elapEl = document.getElementById('ocrSecsElapsed');
      const step1 = document.getElementById('ocrStep1');
      const step2 = document.getElementById('ocrStep2');
      const step3 = document.getElementById('ocrStep3');
      const step4 = document.getElementById('ocrStep4');

      if (!fill) return;

      const timeRatio = Math.min(1.0, elapsed / Math.max(1, targetRemaining + elapsed));
      let timePct = Math.round(6 + (88 * (1 - Math.exp(-2.2 * timeRatio))));
      let displayPct = Math.max(timePct, currentServerPercent);
      displayPct = Math.min(96, Math.max(6, displayPct));

      fill.style.width = `${displayPct}%`;
      if (pctBadge) pctBadge.textContent = `${displayPct}%`;
      if (elapEl) elapEl.textContent = formatTimeDisplay(elapsed);

      // Smooth monotonic countdown without flashing
      if (displayRemaining > 2) {
        if (targetRemaining < displayRemaining) {
          displayRemaining = Math.max(targetRemaining, displayRemaining - 1);
        } else if (targetRemaining > displayRemaining + 8) {
          // If server reports more pages left, smoothly adjust by at most +2s/sec
          displayRemaining += 2;
        } else {
          displayRemaining = Math.max(2, displayRemaining - 1);
        }
      }
      if (remEl) remEl.textContent = `~${formatTimeDisplay(displayRemaining)}`;

      if (displayPct >= 15 && step1 && !step1.classList.contains('completed')) {
        step1.classList.remove('active');
        step1.classList.add('completed');
        if (step2) step2.classList.add('active');
      }
      if (displayPct >= 50 && step2 && !step2.classList.contains('completed')) {
        step2.classList.remove('active');
        step2.classList.add('completed');
        if (step3) step3.classList.add('active');
      }
      if (displayPct >= 80 && step3 && !step3.classList.contains('completed')) {
        step3.classList.remove('active');
        step3.classList.add('completed');
        if (step4) step4.classList.add('active');
      }
    }, 1000);

    // Live backend page progress polling every 1000ms
    ocrProgressPollTimer = setInterval(async () => {
      try {
        const res = await fetch('/api/scan/progress');
        if (res.ok) {
          const prog = await res.json();
          if (prog && prog.active) {
            const phaseText = document.getElementById('ocrPhaseText');
            if (phaseText && prog.message) {
              phaseText.textContent = prog.message;
            }
            if (prog.percent > 0) {
              currentServerPercent = prog.percent;
            }
            if (prog.eta_secs && prog.eta_secs > 0) {
              targetRemaining = prog.eta_secs;
            }
          }
        }
      } catch (err) { }
    }, 1000);
  }

  function stopOCRProgress() {
    if (ocrProgressTimer) {
      clearInterval(ocrProgressTimer);
      ocrProgressTimer = null;
    }
    if (ocrProgressPollTimer) {
      clearInterval(ocrProgressPollTimer);
      ocrProgressPollTimer = null;
    }
    const fill = document.getElementById('ocrProgressFill');
    const pctBadge = document.getElementById('ocrPctBadge');
    const phaseText = document.getElementById('ocrPhaseText');
    const remEl = document.getElementById('ocrSecsRemaining');
    if (fill) fill.style.width = '100%';
    if (pctBadge) pctBadge.textContent = '100%';
    if (remEl) remEl.textContent = '0s';
    if (phaseText) phaseText.textContent = 'Complete! Loading verification window...';
  }

  if (btnRunTestScan) {
    btnRunTestScan.addEventListener('click', async () => {
      startOCRProgress({
        title: 'Running OCR on Israel Timesheet (Daily FC127)...',
        estimatedSecs: 10,
        totalPages: 1
      });

      try {
        const res = await fetch('/api/test-scan', { method: 'POST' });
        const data = await res.json();
        stopOCRProgress();
        setTimeout(() => {
          resetDropzone();
          displayVerificationModal(data);
        }, 350);
      } catch (e) {
        stopOCRProgress();
        resetDropzone();
        showToast('Error running sample scan.', 'error');
      }
    });
  }

  const btnRunTestScanMT = document.getElementById('btnRunTestScanMT');
  if (btnRunTestScanMT) {
    btnRunTestScanMT.addEventListener('click', async () => {
      startOCRProgress({
        title: 'Scanning Sample MT Build Form (Frame Page 1)...',
        estimatedSecs: 12,
        totalPages: 1
      });

      try {
        const res = await fetch('/api/test-scan-mt', { method: 'POST' });
        const data = await res.json();
        stopOCRProgress();
        setTimeout(() => {
          resetDropzone();
          displayVerificationModal(data);
        }, 350);
      } catch (e) {
        stopOCRProgress();
        resetDropzone();
        showToast('Error running MT sample scan.', 'error');
      }
    });
  }

  const btnInitCartMT = document.getElementById('btnInitCartMT');
  if (btnInitCartMT) {
    btnInitCartMT.addEventListener('click', async () => {
      const ok = await confirmDialog({
        title: `Format ${activeCartTab} Build Schedule?`,
        message: `Initialize ${activeCartTab} with all 96 standard MT manufacturing build codes organized by category?`,
        confirmText: 'Format Schedule',
      });
      if (!ok) {
        return;
      }
      try {
        const res = await fetch(`/api/cart/${activeCartTab}/init-mt`, { method: 'POST' });
        const d = await res.json();
        if (d.status === 'success') {
          showToast(`Formatted ${activeCartTab} with ${d.total_codes} MT build codes!`, 'success');
          loadCartData(activeCartTab);
        } else {
          showToast(d.message || 'Failed to initialize cart.', 'error');
        }
      } catch (e) {
        showToast('Error initializing cart with MT codes.', 'error');
      }
    });
  }

  const btnModalPrevPage = document.getElementById('btnModalPrevPage');
  const btnModalNextPage = document.getElementById('btnModalNextPage');
  if (btnModalPrevPage && btnModalNextPage) {
    btnModalPrevPage.addEventListener('click', () => {
      if (modalPageUrls.length > 1 && modalCurrentPageIndex > 0) {
        modalCurrentPageIndex--;
        updateModalPageDisplay();
      }
    });
    btnModalNextPage.addEventListener('click', () => {
      if (modalPageUrls.length > 1 && modalCurrentPageIndex < modalPageUrls.length - 1) {
        modalCurrentPageIndex++;
        updateModalPageDisplay();
      }
    });
  }

  function jumpToModalPage(pageNum) {
    if (!modalPageUrls || modalPageUrls.length === 0) return;
    const p = Math.max(1, Math.min(modalPageUrls.length, parseInt(pageNum || 1, 10) || 1));
    modalCurrentPageIndex = p - 1;
    updateModalPageDisplay();
  }

  function updateModalPageDisplay() {
    if (modalPageUrls.length > 0) {
      modalImgPreview.src = modalPageUrls[modalCurrentPageIndex];
    }
    if (typeof resetModalImageView === 'function') {
      resetModalImageView();
    }
    const activePageNum = modalCurrentPageIndex + 1;
    if (modalRowsTableBody) {
      modalRowsTableBody.querySelectorAll('.modal-task-row').forEach(rowEl => {
        const rp = parseInt(rowEl.dataset.page || '1', 10);
        rowEl.classList.toggle('row-active-page', rp === activePageNum);
      });
    }
    const pager = document.getElementById('modalPageControls');
    const indicator = document.getElementById('modalPageIndicator');
    if (pager && indicator) {
      if (modalPageUrls.length > 1) {
        pager.style.display = 'flex';
        indicator.textContent = `Page ${modalCurrentPageIndex + 1} of ${modalPageUrls.length}`;
      } else {
        pager.style.display = 'none';
      }
    }
  }

  async function handleDesktopUpload(file) {
    const isPdf = file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf');
    let pageCount = 1;
    let estSecs = 12;

    if (isPdf) {
      pageCount = await getPdfPageCount(file);
      // Calibrated fast benchmark: ~8s per page (~52s for 7 pages)
      estSecs = Math.max(12, Math.round(pageCount * 8));
    } else if (file.size > 2500000) {
      estSecs = 15;
    }

    startOCRProgress({
      title: `Analyzing ${file.name}${pageCount > 1 ? ` (${pageCount} Pages)` : ''}...`,
      estimatedSecs: estSecs,
      totalPages: pageCount
    });

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch('/api/scan', { method: 'POST', body: formData });
      const data = await res.json();
      stopOCRProgress();

      setTimeout(() => {
        resetDropzone();
        if (!res.ok || data.status !== 'success') {
          showToast(data.message || 'Scanning failed.', 'error');
          return;
        }
        displayVerificationModal(data);
      }, 350);
    } catch (e) {
      stopOCRProgress();
      resetDropzone();
      showToast('Could not connect to OCR service.', 'error');
    }
  }

  function resetDropzone() {
    if (!desktopDropzone) return;
    desktopDropzone.innerHTML = `
      <div class="dropzone-icon">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
        </svg>
      </div>
      <div class="dropzone-text">Click or drag scanned timesheet document here</div>
      <div class="dropzone-sub">Supports multi-page PDF feeder stacks, PNG, JPG scanned pages. Automatically recognizes workers, tasks, hours & cart tabs!</div>
    `;
    if (desktopFileInput) desktopFileInput.value = '';
  }

  // ==========================================
  // 9. OCR Verification Modal
  // ==========================================
  function displayVerificationModal(data) {
    currentDesktopImageName = data.image_name || "";
    currentDesktopRawText = data.raw_text || "";
    modalPageUrls = data.page_urls || [data.image_url || ""];
    modalCurrentPageIndex = 0;
    updateModalPageDisplay();

    modalWorkerName.value = data.worker_name || "";
    modalDate.value = data.date || getTodayFormatted();
    modalRawText.textContent = data.raw_text || "(No raw OCR text)";

    const chkCount = data.checkbox_count || 0;
    modalCheckboxBadge.textContent = `${chkCount} Checkboxes Detected`;

    const rows = data.rows || [];
    const pageLabel = (data.total_pages && data.total_pages > 1) ? ` (${data.total_pages} Scanned Pages)` : '';
    modalRowCountBadge.textContent = `${rows.length} Tasks Extracted${pageLabel}`;

    // Update active engine badge with exact model name & fallback state
    const modalEngineBadge = document.getElementById('modalEngineBadge');
    if (modalEngineBadge) {
      const eng = data.engine || '';
      if (eng.includes('RapidOCR')) {
        modalEngineBadge.textContent = '⚙️ Offline RapidOCR';
        modalEngineBadge.style.background = '#f3f4f6';
        modalEngineBadge.style.color = '#374151';
      } else if (eng.includes('Fallback')) {
        modalEngineBadge.textContent = `⚠️ ${eng.replace('Gemini Cloud Vision ', '')}`;
        modalEngineBadge.style.background = '#fef3c7';
        modalEngineBadge.style.color = '#92400e';
      } else {
        const modelMatch = eng.match(/\(([^)]+)\)/);
        modalEngineBadge.textContent = modelMatch
          ? `✨ Gemini Vision · ${modelMatch[1]}`
          : '✨ Gemini Cloud Vision';
        modalEngineBadge.style.background = '#dbeafe';
        modalEngineBadge.style.color = '#1e40af';
      }
    }

    // Display cloud quota / fallback / flagged page warning if present
    const cloudWarnBanner = document.getElementById('modalCloudWarningBanner');
    const cloudWarnText = document.getElementById('modalCloudWarningText');
    const flaggedChipsEl = document.getElementById('modalFlaggedPageChips');
    const flaggedPages = data.flagged_pages || [];
    if (flaggedChipsEl) {
      flaggedChipsEl.innerHTML = flaggedPages.map(fp =>
        `<button type="button" class="btn-flagged-page-chip" data-jump-page="${fp.page}" title="${escapeHtml(fp.reason || '')}">📄 Check Page ${fp.page}</button>`
      ).join('');
      flaggedChipsEl.querySelectorAll('[data-jump-page]').forEach(btn => {
        btn.addEventListener('click', () => {
          const pg = parseInt(btn.getAttribute('data-jump-page'), 10);
          jumpToModalPage(pg);
        });
      });
    }
    if (cloudWarnBanner) {
      if (data.cloud_warning || flaggedPages.length > 0) {
        cloudWarnBanner.style.display = 'flex';
        if (cloudWarnText) {
          cloudWarnText.textContent = data.cloud_warning
            ? `Review Needed: ${data.cloud_warning}`
            : `${flaggedPages.length} page(s) flagged for quick manual review — click a row or page pill to view side-by-side.`;
        }
      } else {
        cloudWarnBanner.style.display = 'none';
      }
    }

    renderModalRows(rows);
    recalcModalTotal();
    if (flaggedPages.length > 0 && modalPageUrls.length > 1) {
      jumpToModalPage(flaggedPages[0].page);
    } else {
      updateModalPageDisplay();
    }
    const partialBanner = document.getElementById('modalPartialWarning');
    const partialText = document.getElementById('modalPartialWarningText');
    if (partialBanner && data.partial_count > 0) {
      partialBanner.style.display = 'flex';
      if (partialText) partialText.textContent = `⚠️ ${data.partial_count} entries are partially filled. Please verify or complete highlighted fields before saving.`;
    } else if (partialBanner) {
      partialBanner.style.display = 'none';
    }
    if (data.is_new_cart) {
      showToast(`ℹ️ Detected new Food Cart tab: ${data.cart_id}. Automatically added to system.`, 'info');
      if (typeof loadCartTabs === 'function') loadCartTabs();
    }
    desktopVerifyModal.classList.remove('hidden');

    // Auto-focus first input for instant keyboard flow
    setTimeout(() => {
      const firstInput = desktopVerifyModal.querySelector('.modal-task-row input.row-timein, .modal-task-row input.row-task, #modalWorkerName');
      if (firstInput) firstInput.focus();
    }, 60);
  }

  function renderModalRows(rows) {
    modalRowsTableBody.innerHTML = '';
    rows.forEach(r => addModalRowToTable(r));
  }

  function addModalRowToTable(r = {}) {
    const tr = document.createElement('tr');
    tr.className = 'modal-task-row';
    const rowPage = parseInt(r.page || 1, 10) || 1;
    tr.dataset.page = String(rowPage);

    const defaultCart = r.cart_id || (activeCartTab !== '__ALL__' ? activeCartTab : "FC127");
    const defaultType = r.type || "Build";
    const initialDuration = (r.time_in && r.time_out) ? calculateDuration(r.time_in, r.time_out) : (r.duration || '0:00:00');
    const initialDate = r.date || (modalDate ? modalDate.value.trim() : '') || getTodayFormatted();
    if (r.is_partial || initialDuration === '0:00:00') {
      tr.classList.add('row-needs-review');
    }

    const reviewNoteHtml = r.review_reason
      ? `<div class="row-review-note">⚠️ ${escapeHtml(r.review_reason)}</div>`
      : '';

    tr.innerHTML = `
      <td><button type="button" class="btn-page-jump ${r.is_partial ? 'flagged' : ''}" title="Show Page ${rowPage} beside this entry">P${rowPage}</button></td>
      <td>
        <input type="text" class="row-input-compact row-task" value="${escapeHtml(r.task || '')}" placeholder="Task description">
        ${reviewNoteHtml}
      </td>
      <td><input type="text" list="taskCodesDatalist" class="row-input-compact row-code" value="${escapeHtml(r.code || '')}" placeholder="e.g. S6" style="text-transform: uppercase;"></td>
      <td><input type="text" class="row-input-compact row-category" value="${escapeHtml(r.category || 'Misc.')}"></td>
      <td>
        <select class="row-input-compact row-type">
          <option value="Build" ${defaultType === 'Build' ? 'selected' : ''}>Build</option>
          <option value="Outfitting" ${defaultType === 'Outfitting' ? 'selected' : ''}>Outfitting</option>
          <option value="Reconditioning" ${defaultType === 'Reconditioning' ? 'selected' : ''}>Reconditioning</option>
        </select>
      </td>
      <td><input type="text" class="row-input-compact row-date" value="${escapeHtml(initialDate)}" placeholder="MM/DD"></td>
      <td><input type="text" class="row-input-compact row-timein" value="${escapeHtml(r.time_in !== undefined ? r.time_in : '08:00 AM')}" placeholder="e.g. 8:00 AM"></td>
      <td><input type="text" class="row-input-compact row-timeout" value="${escapeHtml(r.time_out !== undefined ? r.time_out : '12:00 PM')}" placeholder="e.g. 10:45 AM"></td>
      <td><input type="text" class="row-input-compact row-duration" value="${escapeHtml(initialDuration)}" readonly style="font-weight: 700; color: #047857; background-color: #f0fdf4; cursor: default;"></td>
      <td><input type="text" list="cartTabsDatalist" class="row-input-compact row-cart" value="${escapeHtml(defaultCart)}" style="font-weight: 600;"></td>
      <td style="text-align: center; white-space: nowrap;">
        <button type="button" class="btn-table-action btn-dup-row btn-dup-modal-row" title="Duplicate row below" style="margin-right: 2px;">⧉</button>
        <button type="button" class="btn-remove-row" title="Delete Row">&times;</button>
      </td>
    `;

    const pageBtn = tr.querySelector('.btn-page-jump');
    if (pageBtn) {
      pageBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        jumpToModalPage(rowPage);
      });
    }
    tr.addEventListener('focusin', () => {
      if (modalPageUrls.length > 1 && (modalCurrentPageIndex + 1) !== rowPage) {
        jumpToModalPage(rowPage);
      }
    });
    tr.addEventListener('click', () => {
      if (modalPageUrls.length > 1 && (modalCurrentPageIndex + 1) !== rowPage) {
        jumpToModalPage(rowPage);
      }
    });

    const codeInput = tr.querySelector('.row-code');
    if (codeInput) {
      codeInput.addEventListener('change', () => {
        const val = codeInput.value.trim().toUpperCase();
        const allCodes = [...(codesDatabase.mt_codes || []), ...(codesDatabase.ot_codes || []), ...(codesDatabase.rt_codes || [])];
        const match = allCodes.find(c => c.code.toUpperCase() === val);
        if (match) {
          const catEl = tr.querySelector('.row-category');
          if (catEl) catEl.value = match.category;
          const typeEl = tr.querySelector('.row-type');
          if (typeEl) typeEl.value = match.type;
          const taskInput = tr.querySelector('.row-task');
          if (taskInput && (!taskInput.value.trim() || taskInput.value === 'Task')) {
            taskInput.value = match.task;
          }
        }
      });
    }

    const timeInInput = tr.querySelector('.row-timein');
    const timeOutInput = tr.querySelector('.row-timeout');
    const durationInput = tr.querySelector('.row-duration');

    function updateRowDuration() {
      const allRows = modalRowsTableBody ? Array.from(modalRowsTableBody.querySelectorAll('.modal-task-row')) : [];
      const thisIdx = allRows.indexOf(tr);
      if (thisIdx > 0 && timeInInput && timeInInput.value.trim()) {
        const prevRow = allRows[thisIdx - 1];
        const prevTimeOut = prevRow ? prevRow.querySelector('.row-timeout') : null;
        if (prevTimeOut && !prevTimeOut.value.trim()) {
          prevTimeOut.value = timeInInput.value.trim();
          const prevTimeIn = prevRow.querySelector('.row-timein');
          const prevDur = prevRow.querySelector('.row-duration');
          if (prevTimeIn && prevDur) {
            prevDur.value = calculateDuration(prevTimeIn.value, prevTimeOut.value);
          }
        }
      }

      if (durationInput && timeInInput && timeOutInput) {
        durationInput.value = calculateDuration(timeInInput.value, timeOutInput.value);
        if (durationInput.value === '0:00:00') {
          tr.classList.add('row-needs-review');
        } else {
          tr.classList.remove('row-needs-review');
        }
      }
      recalcModalTotal();
    }

    if (timeInInput) {
      timeInInput.addEventListener('input', updateRowDuration);
      timeInInput.addEventListener('change', updateRowDuration);
    }
    if (timeOutInput) {
      timeOutInput.addEventListener('input', updateRowDuration);
      timeOutInput.addEventListener('change', updateRowDuration);
    }

    const dupBtn = tr.querySelector('.btn-dup-modal-row');
    if (dupBtn) {
      dupBtn.addEventListener('click', () => {
        const curTask = (tr.querySelector('.row-task') || {}).value || '';
        const curCode = (tr.querySelector('.row-code') || {}).value || '';
        const curCat = (tr.querySelector('.row-category') || {}).value || 'Misc.';
        const curType = (tr.querySelector('.row-type') || {}).value || 'Build';
        const curDate = (tr.querySelector('.row-date') || {}).value || getTodayFormatted();
        const curOut = (tr.querySelector('.row-timeout') || {}).value || '';
        const curCart = (tr.querySelector('.row-cart') || {}).value || 'FC127';
        const cloneSeed = {
          page: rowPage,
          task: curTask,
          code: curCode,
          category: curCat,
          type: curType,
          date: curDate,
          time_in: curOut || ((tr.querySelector('.row-timein') || {}).value || '08:00 AM'),
          time_out: '',
          duration: '0:00:00',
          cart_id: curCart,
        };
        const prevCount = modalRowsTableBody ? modalRowsTableBody.children.length : 0;
        addModalRowToTable(cloneSeed);
        if (modalRowsTableBody && modalRowsTableBody.children.length > prevCount) {
          const newTr = modalRowsTableBody.lastElementChild;
          if (newTr && tr.nextSibling !== newTr) {
            modalRowsTableBody.insertBefore(newTr, tr.nextSibling);
          }
          const toutFocus = newTr ? newTr.querySelector('.row-timeout') : null;
          if (toutFocus) toutFocus.focus();
        }
        recalcModalTotal();
      });
    }

    const removeBtn = tr.querySelector('.btn-remove-row');
    if (removeBtn) {
      removeBtn.addEventListener('click', () => {
        tr.remove();
        recalcModalTotal();
      });
    }

    if (modalRowsTableBody) {
      modalRowsTableBody.appendChild(tr);
    }
  }

  if (btnAddModalRow) {
    btnAddModalRow.addEventListener('click', () => {
      const allRows = modalRowsTableBody ? modalRowsTableBody.querySelectorAll('.modal-task-row') : [];
      let nextStart = "08:00 AM";
      let prevDate = (modalDate && modalDate.value.trim()) || getTodayFormatted();
      if (allRows && allRows.length > 0) {
        const lastRow = allRows[allRows.length - 1];
        const lastTout = lastRow ? lastRow.querySelector('.row-timeout') : null;
        if (lastTout && lastTout.value && lastTout.value.trim()) {
          nextStart = lastTout.value.trim();
        }
        const lastDate = lastRow ? lastRow.querySelector('.row-date') : null;
        if (lastDate && lastDate.value && lastDate.value.trim()) {
          prevDate = lastDate.value.trim();
        }
      }

      addModalRowToTable({
        task: "",
        code: "",
        category: "Misc.",
        type: "Build",
        date: prevDate,
        time_in: nextStart,
        time_out: "",
        duration: "0:00:00",
        cart_id: activeCartTab !== '__ALL__' ? activeCartTab : "FC127"
      });
      recalcModalTotal();
    });
  }

  function recalcModalTotal() {
    let totalMinutes = 0;
    const durInputs = modalRowsTableBody ? modalRowsTableBody.querySelectorAll('.row-duration') : [];
    durInputs.forEach(input => {
      const parts = input.value.split(':');
      if (parts.length >= 2) {
        const hrs = parseInt(parts[0]) || 0;
        const mins = parseInt(parts[1]) || 0;
        totalMinutes += (hrs * 60) + mins;
      }
    });

    const h = Math.floor(totalMinutes / 60);
    const m = totalMinutes % 60;
    if (modalTotalCalculatedHours) {
      modalTotalCalculatedHours.textContent = `${h}:${String(m).padStart(2, '0')}:00`;
    }
  }

  function closeModal() {
    if (desktopVerifyModal) desktopVerifyModal.classList.add('hidden');
  }

  // 1-Click Partial Fill & Clean Actions
  const btnAutoFillPartial = document.getElementById('btnAutoFillPartial');
  const btnRemoveIncomplete = document.getElementById('btnRemoveIncomplete');

  if (btnAutoFillPartial) {
    btnAutoFillPartial.addEventListener('click', () => {
      const trs = modalRowsTableBody ? Array.from(modalRowsTableBody.querySelectorAll('.modal-task-row')) : [];
      let fixed = 0;
      trs.forEach((tr, idx) => {
        const tinEl = tr.querySelector('.row-timein');
        const toutEl = tr.querySelector('.row-timeout');
        const durEl = tr.querySelector('.row-duration');
        let tin = tinEl ? tinEl.value.trim() : '';
        let tout = toutEl ? toutEl.value.trim() : '';

        if (tin && !tout) {
          if (idx + 1 < trs.length) {
            const nextIn = trs[idx + 1].querySelector('.row-timein');
            if (nextIn && nextIn.value.trim()) tout = nextIn.value.trim();
          }
          if (!tout) tout = '12:00 PM';
          if (toutEl) toutEl.value = tout;
          fixed++;
        }
        if (!tin && tout) {
          if (idx > 0) {
            const prevOut = trs[idx - 1].querySelector('.row-timeout');
            if (prevOut && prevOut.value.trim()) tin = prevOut.value.trim();
          }
          if (!tin) tin = '08:00 AM';
          if (tinEl) tinEl.value = tin;
          fixed++;
        }
        if (tin && tout && durEl) {
          durEl.value = calculateDuration(tin, tout);
        }
        tr.classList.remove('row-needs-review');
        tr.style.backgroundColor = '';
        tr.style.borderLeft = '';
      });
      recalcModalTotal();
      const partialBanner = document.getElementById('modalPartialWarning');
      if (partialBanner) partialBanner.style.display = 'none';
      showToast(`✓ Auto-filled ${fixed} partial time entries!`);
    });
  }

  if (btnRemoveIncomplete) {
    btnRemoveIncomplete.addEventListener('click', () => {
      const trs = modalRowsTableBody ? Array.from(modalRowsTableBody.querySelectorAll('.modal-task-row')) : [];
      let removed = 0;
      trs.forEach(tr => {
        const tinEl = tr.querySelector('.row-timein');
        const toutEl = tr.querySelector('.row-timeout');
        const tin = tinEl ? tinEl.value.trim() : '';
        const tout = toutEl ? toutEl.value.trim() : '';
        if (!tin || !tout) {
          tr.remove();
          removed++;
        }
      });
      recalcModalTotal();
      const partialBanner = document.getElementById('modalPartialWarning');
      if (partialBanner) partialBanner.style.display = 'none';
      showToast(`Removed ${removed} incomplete rows.`);
    });
  }

  // App Version & Manual Update Handler (automatic checks only run when launching the app)
  const appVersionBadge = document.getElementById('appVersionBadge');
  const updateAvailablePill = document.getElementById('updateAvailablePill');

  async function handleAppUpdateClick() {
    try {
      showToast("🔍 Checking GitHub for updates...");
      const res = await fetch('/api/app/check-update');
      const data = await res.json();
      if (data && data.is_update_available) {
        const ok = await confirmDialog({
          title: 'New Update Available',
          message: `Version: ${data.latest_version}\n${data.release_notes ? data.release_notes + '\n\n' : ''}Install this update from GitHub now?`,
          confirmText: 'Install Update',
        });
        if (ok) {
          showToast("⬇️ Pulling latest updates from GitHub... Please wait.", 'info', 8000);
          const upRes = await fetch('/api/app/update', { method: 'POST' });
          const upData = await upRes.json();
          if (upData.status === 'success') {
            showToast(upData.message || 'Updated successfully! Reloading...', 'success');
            setTimeout(() => window.location.reload(), 900);
          } else {
            showToast(upData.message || 'Could not automatically apply update.', 'error', 5000);
          }
        }
      } else {
        showToast(`✓ AFCR Timesheet v${data.current_version || '2.1.0'} is up to date!`);
      }
    } catch (err) {
      showToast('Could not check updates: ' + err.message, 'error');
    }
  }

  if (appVersionBadge) {
    appVersionBadge.addEventListener('click', handleAppUpdateClick);
  }

  if (btnCloseModal) btnCloseModal.addEventListener('click', closeModal);
  if (btnCancelModal) btnCancelModal.addEventListener('click', closeModal);

  if (btnSaveModal) {
    btnSaveModal.addEventListener('click', async () => {
      const rows = [];
      const trs = modalRowsTableBody ? modalRowsTableBody.querySelectorAll('.modal-task-row') : [];
      let hasValidationError = false;
      let errorMsg = "";

      for (let idx = 0; idx < trs.length; idx++) {
        const tr = trs[idx];
        const taskEl = tr.querySelector('.row-task');
        const codeEl = tr.querySelector('.row-code');
        const catEl = tr.querySelector('.row-category');
        const typeEl = tr.querySelector('.row-type');
        const dateEl = tr.querySelector('.row-date');
        const tinEl = tr.querySelector('.row-timein');
        const toutEl = tr.querySelector('.row-timeout');
        const durEl = tr.querySelector('.row-duration');
        const cartEl = tr.querySelector('.row-cart');

        const taskVal = taskEl ? taskEl.value.trim() : "";
        const codeVal = codeEl ? codeEl.value.trim().toUpperCase() : "";
        const catVal = catEl ? catEl.value.trim() : "Misc.";
        const typeVal = typeEl ? typeEl.value : "Build";
        const dateVal = (dateEl && dateEl.value.trim()) || (modalDate ? modalDate.value.trim() : "") || getTodayFormatted();
        const tinVal = tinEl ? tinEl.value.trim() : "";
        const toutVal = toutEl ? toutEl.value.trim() : "";
        const durVal = durEl ? durEl.value.trim() : "0:00:00";
        const cartVal = (cartEl && cartEl.value.trim()) || "FC127";

        if (!tinVal) {
          hasValidationError = true;
          errorMsg = `Row #${idx + 1} is missing a Start Time.`;
          if (tinEl && typeof tinEl.focus === 'function') tinEl.focus();
          break;
        }

        if (!toutVal) {
          hasValidationError = true;
          errorMsg = `Row #${idx + 1} is missing an End Time.`;
          if (toutEl && typeof toutEl.focus === 'function') toutEl.focus();
          break;
        }

        rows.push({
          task: taskVal || "General Work",
          code: codeVal,
          category: catVal || "Misc.",
          type: typeVal,
          date: dateVal,
          time_in: tinVal,
          time_out: toutVal,
          duration: durVal || "0:00:00",
          cart_id: cartVal
        });
      }

      if (hasValidationError) {
        showToast(errorMsg, 'error');
        return;
      }

      if (rows.length === 0) {
        showToast('Please add at least one task row.', 'error');
        return;
      }

      const workerNameVal = modalWorkerName.value.trim();
      if (!workerNameVal) {
        showToast('Please enter or confirm the Worker Name.', 'error');
        modalWorkerName.focus();
        return;
      }

      const payload = {
        source: "Office Scanner",
        worker_name: workerNameVal,
        date: modalDate.value.trim() || getTodayFormatted(),
        rows: rows,
        image_name: currentDesktopImageName,
        raw_text: currentDesktopRawText
      };

      btnSaveModal.disabled = true;
      btnSaveModal.textContent = "Saving & Syncing...";

      try {
        const res = await fetch('/api/submit', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const result = await res.json();
        btnSaveModal.disabled = false;
        btnSaveModal.textContent = "Save & Sync to Google Sheets & CSV";

        if (res.ok && result.status === 'success') {
          closeModal();
          loadCartSummaries();
          loadCartData(activeCartTab !== '__ALL__' ? activeCartTab : "FC127");
          loadGoogleSheetsStatus();
          const tabsUpdated = (result.tabs_updated || []).join(', ');
          showToast(`✓ Successfully saved ${result.rows_saved} entries to [${tabsUpdated}]!`);
        } else {
          showToast(result.message || 'Error saving timesheet.', 'error');
        }
      } catch (e) {
        btnSaveModal.disabled = false;
        btnSaveModal.textContent = "Save & Sync to Google Sheets & CSV";
        showToast('Failed to submit timesheet.', 'error');
      }
    });
  }

  // ==========================================
  // 10. Google Sheets Integration Logic
  // ==========================================
  async function loadGoogleSheetsStatus() {
    try {
      const res = await fetch('/api/google-sheets/status');
      if (!res.ok) return;
      const data = await res.json();
      const dot = googleSheetsBadge ? googleSheetsBadge.querySelector('.sync-dot') : null;

      if (data.connected) {
        if (dot) dot.className = 'sync-dot connected';
        if (googleSheetsBadgeText) googleSheetsBadgeText.textContent = `Google Sheet: ${data.title || 'Connected'}`;
        if (gsheetStatusTitle) gsheetStatusTitle.textContent = `Google Sheet Connected: "${data.title}"`;
        if (gsheetStatusSub) gsheetStatusSub.textContent = `Live syncing to ${data.worksheets ? data.worksheets.length : '10+'} trailer tabs on Google Drive.`;
        if (googleSheetsBanner) googleSheetsBanner.classList.remove('warning');

        if (data.url && btnOpenSpreadsheetLink) {
          btnOpenSpreadsheetLink.href = data.url;
          btnOpenSpreadsheetLink.classList.remove('hidden');
        }
        if (btnSyncAllSheets) btnSyncAllSheets.classList.remove('hidden');
        if (btnReconnectGoogleBanner) btnReconnectGoogleBanner.classList.add('hidden');
      } else {
        if (dot) dot.className = 'sync-dot warning';
        if (googleSheetsBadgeText) googleSheetsBadgeText.textContent = data.oauth_expired ? 'Google: Reconnect Needed' : 'Google Sheet: Setup Required';
        if (gsheetStatusTitle) gsheetStatusTitle.textContent = data.oauth_expired ? 'Google Sign-In Expired' : 'Google Sheets: Credentials Needed';
        if (gsheetStatusSub) gsheetStatusSub.textContent = data.error || "Click 'Google Sheets' to connect your shared Google Sheet.";
        if (googleSheetsBanner) googleSheetsBanner.classList.add('warning');
        if (btnOpenSpreadsheetLink) btnOpenSpreadsheetLink.classList.add('hidden');
        if (btnSyncAllSheets) btnSyncAllSheets.classList.add('hidden');
        if (btnReconnectGoogleBanner) {
          btnReconnectGoogleBanner.classList.toggle('hidden', !data.oauth_expired);
        }
      }

      if (data.settings) {
        if (settingSheetUrl) settingSheetUrl.value = data.settings.google_sheet_id_or_url || '';
        if (settingSheetTitle) settingSheetTitle.value = data.settings.google_sheet_title || 'FC TIMES_ FC121-130';
        if (settingSyncEnabled) settingSyncEnabled.checked = data.settings.google_sheets_enabled !== false;
        if (credsStatusText) {
          credsStatusText.textContent = data.settings.has_credentials ? "✓ Key file installed (google_credentials.json)" : "Missing key file";
          credsStatusText.style.color = data.settings.has_credentials ? "#15803d" : "#b45309";
        }
      }
    } catch (e) {
      console.warn("Could not check Google Sheets status:", e);
    }
  }

  function openGoogleSettings() {
    if (googleSettingsModal) googleSettingsModal.classList.remove('hidden');
    if (googleTestResultBox) googleTestResultBox.style.display = 'none';
  }
  window.openGoogleSettings = openGoogleSettings;
  window.openGoogleSettingsModal = openGoogleSettings;

  function closeGoogleSettings() {
    if (googleSettingsModal) googleSettingsModal.classList.add('hidden');
  }
  window.closeGoogleSettings = closeGoogleSettings;

  if (btnOpenGoogleSettings) btnOpenGoogleSettings.addEventListener('click', openGoogleSettings);
  if (btnConfigureGoogleSheets) btnConfigureGoogleSheets.addEventListener('click', openGoogleSettings);
  if (btnReconnectGoogleBanner) {
    btnReconnectGoogleBanner.addEventListener('click', () => {
      openGoogleSettings();
      if (typeof window.gsShowTab === 'function') window.gsShowTab('oauth');
      if (typeof window.gsLoadWizardState === 'function') window.gsLoadWizardState();
    });
  }
  if (btnCheckGoogleSync) btnCheckGoogleSync.addEventListener('click', openGoogleSettings);

  if (btnCloseGoogleModal) btnCloseGoogleModal.addEventListener('click', closeGoogleSettings);
  if (btnCancelGoogleModal) btnCancelGoogleModal.addEventListener('click', closeGoogleSettings);

  if (btnSaveGoogleSettings) {
    btnSaveGoogleSettings.addEventListener('click', async () => {
      const payload = {
        google_sheet_id_or_url: settingSheetUrl ? settingSheetUrl.value.trim() : '',
        google_sheet_title: settingSheetTitle ? settingSheetTitle.value.trim() : 'FC TIMES_ FC121-130',
        google_sheets_enabled: settingSyncEnabled ? settingSyncEnabled.checked : true
      };

      try {
        const res = await fetch('/api/google-sheets/settings', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        if (res.ok) {
          closeGoogleSettings();
          loadGoogleSheetsStatus();
          showToast('Google Sheets settings saved.');
        }
      } catch (e) {
        showToast('Failed to save settings.', 'error');
      }
    });
  }

  if (btnTestGoogleConnection) {
    btnTestGoogleConnection.addEventListener('click', async () => {
      if (!googleTestResultBox) return;
      googleTestResultBox.style.display = 'block';
      googleTestResultBox.style.background = '#f1f5f9';
      googleTestResultBox.style.color = '#334155';
      googleTestResultBox.textContent = "Connecting to Google Cloud & reading spreadsheet...";

      try {
        if (settingSheetUrl && settingSheetUrl.value.trim()) {
          await fetch('/api/google-sheets/settings', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              google_sheet_id_or_url: settingSheetUrl.value.trim(),
              google_sheets_enabled: settingSyncEnabled ? settingSyncEnabled.checked : true
            })
          });
        }

        const res = await fetch('/api/google-sheets/status');
        const data = await res.json();
        if (data.connected) {
          googleTestResultBox.style.background = '#f0fdf4';
          googleTestResultBox.style.color = '#15803d';
          googleTestResultBox.innerHTML = `
            <strong>✓ Connected Successfully!</strong><br>
            Title: ${escapeHtml(data.title)}<br>
            Tabs found: ${(data.worksheets || []).slice(0, 10).join(', ')}${(data.worksheets || []).length > 10 ? '...' : ''}
          `;
        } else {
          googleTestResultBox.style.background = '#fef2f2';
          googleTestResultBox.style.color = '#b91c1c';
          googleTestResultBox.innerHTML = `
            <strong>Connection Failed</strong><br>
            ${escapeHtml(data.error || 'Unknown error')}
          `;
        }
      } catch (e) {
        googleTestResultBox.style.background = '#fef2f2';
        googleTestResultBox.style.color = '#b91c1c';
        googleTestResultBox.textContent = `Error: ${e.message}`;
      }
    });
  }

  if (btnUploadCreds && credsFileInput) {
    btnUploadCreds.addEventListener('click', () => credsFileInput.click());
  }

  if (credsFileInput) {
    credsFileInput.addEventListener('change', async (e) => {
      const file = e.target.files ? e.target.files[0] : null;
      if (!file) return;

      const fd = new FormData();
      fd.append('file', file);
      if (credsStatusText) credsStatusText.textContent = "Uploading key...";

      try {
        const res = await fetch('/api/google-sheets/upload-credentials', {
          method: 'POST',
          body: fd
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
          if (credsStatusText) {
            credsStatusText.textContent = "✓ Key uploaded successfully!";
            credsStatusText.style.color = "#15803d";
          }
          loadGoogleSheetsStatus();
        } else {
          showToast(data.message || 'Upload failed.', 'error');
        }
      } catch (e) {
        showToast('Upload error.', 'error');
      }
    });
  }

  // ==========================================
  // 11. Scans Folder & Utilities
  // ==========================================
  let isOpeningFolder = false;
  async function triggerScansFolder(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (isOpeningFolder) return;
    isOpeningFolder = true;
    try {
      const res = await fetch('/api/open-folder', { method: 'POST' });
      const data = await res.json();
      if (res.ok && data.status === 'success') {
        showToast('📂 Opened AFCR_Scans folder on Desktop', 'info');
      } else {
        showToast('Could not open folder: ' + (data.message || 'Unknown error'), 'error');
      }
    } catch (e) {
      showToast('Could not trigger desktop folder open.', 'error');
    } finally {
      setTimeout(() => { isOpeningFolder = false; }, 600);
    }
  }
  window.triggerScansFolder = triggerScansFolder;

  if (btnOpenFolder) {
    btnOpenFolder.addEventListener('click', triggerScansFolder);
  }

  // calculateDuration provided by AFCRUtils (ui_helpers.js)

  if (btnSyncAllSheets) {
    btnSyncAllSheets.addEventListener('click', async () => {
      const ok = await confirmDialog({
        title: 'Push All Tabs to Google Sheets?',
        message: 'Sync all Food Cart trailer tabs into your Google Sheet so tabs and rows match?',
        confirmText: 'Sync All Tabs',
      });
      if (!ok) return;
      btnSyncAllSheets.disabled = true;
      btnSyncAllSheets.innerHTML = '⏳ Syncing tabs...';
      try {
        const res = await fetch('/api/google-sheets/sync-all', { method: 'POST' });
        const d = await res.json();
        if (d.status === 'success') {
          showToast(`✓ Successfully synced ${d.count} cart tabs to Google Sheets!`, 'success');
          loadGoogleSheetsStatus();
        } else {
          showToast('Sync alert: ' + (d.errors || []).join(', '), 'error', 5000);
        }
      } catch (e) {
        showToast('Failed to sync all tabs: ' + e.message, 'error');
      } finally {
        btnSyncAllSheets.disabled = false;
        btnSyncAllSheets.innerHTML = '🔄 Push All Tabs to Sheet';
      }
    });
  }

  // ==========================================
  // Power-User Keyboard Shortcuts
  // ==========================================
  document.addEventListener('keydown', (e) => {
    // Esc closing is handled globally in ui_helpers.js.

    // 1. Ctrl+Enter or Cmd+Enter submits the open modal
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      if (manualEntryModal && !manualEntryModal.classList.contains('hidden')) {
        e.preventDefault();
        btnSaveManualModal.click();
        return;
      }
      if (quickAddRowModal && !quickAddRowModal.classList.contains('hidden')) {
        e.preventDefault();
        btnSaveQuickAddRow.click();
        return;
      }
      if (editRowModal && !editRowModal.classList.contains('hidden')) {
        e.preventDefault();
        btnSaveEditRow.click();
        return;
      }
      if (desktopVerifyModal && !desktopVerifyModal.classList.contains('hidden')) {
        e.preventDefault();
        btnSaveModal.click();
        return;
      }
    }

    // 3. Alt+N opens "Enter Timesheet (By Hand)"
    if (e.altKey && (e.key === 'n' || e.key === 'N')) {
      e.preventDefault();
      if (btnOpenManualModal) btnOpenManualModal.click();
      return;
    }

    // 4. "/" focuses the trailer rows search bar when not typing
    if (e.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) {
      e.preventDefault();
      if (cartFilterSearch) {
        cartFilterSearch.focus();
        cartFilterSearch.select();
      }
      return;
    }
  });

  // ==========================================
  // 12. Team Roster & Trailer Tabs Management
  // ==========================================
  function openRosterModal() {
    renderRosterManager();
    if (teamTrailersModal) teamTrailersModal.classList.remove('hidden');
  }
  window.openRosterModal = openRosterModal;

  function closeRosterModal() {
    if (teamTrailersModal) teamTrailersModal.classList.add('hidden');
  }
  window.closeRosterModal = closeRosterModal;

  if (btnOpenRosterModal) {
    btnOpenRosterModal.addEventListener('click', openRosterModal);
  }

  if (btnCloseRosterModal) btnCloseRosterModal.addEventListener('click', closeRosterModal);
  if (btnCloseRosterModalBottom) btnCloseRosterModalBottom.addEventListener('click', closeRosterModal);

  if (tabRosterWorkers && tabRosterTrailers) {
    tabRosterWorkers.addEventListener('click', () => {
      tabRosterWorkers.classList.add('gs-wizard-tab-active');
      tabRosterWorkers.style.fontWeight = '700';
      tabRosterWorkers.style.color = 'var(--brand-navy)';
      tabRosterTrailers.classList.remove('gs-wizard-tab-active');
      tabRosterTrailers.style.fontWeight = '600';
      tabRosterTrailers.style.color = 'var(--text-secondary)';
      if (paneWorkers) paneWorkers.style.display = '';
      if (paneTrailers) paneTrailers.style.display = 'none';
    });

    tabRosterTrailers.addEventListener('click', () => {
      tabRosterTrailers.classList.add('gs-wizard-tab-active');
      tabRosterTrailers.style.fontWeight = '700';
      tabRosterTrailers.style.color = 'var(--brand-navy)';
      tabRosterWorkers.classList.remove('gs-wizard-tab-active');
      tabRosterWorkers.style.fontWeight = '600';
      tabRosterWorkers.style.color = 'var(--text-secondary)';
      if (paneTrailers) paneTrailers.style.display = '';
      if (paneWorkers) paneWorkers.style.display = 'none';
    });
  }

  function renderRosterManager() {
    const workers = activeWorkers || [];
    const trailers = configuredCartTabs || [];
    if (workerCountBadge) workerCountBadge.textContent = workers.length;
    if (trailerCountBadge) trailerCountBadge.textContent = trailers.length;

    if (rosterBadgesList) {
      rosterBadgesList.innerHTML = workers.map(w => {
        return `<span style="display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; background: white; border: 1px solid var(--border); border-radius: 20px; font-size: 0.82rem; font-weight: 600; color: var(--brand-navy);">
          ${escapeHtml(w)}
          <button type="button" data-del-worker="${escapeHtml(w)}" style="background: none; border: none; cursor: pointer; color: #ef4444; font-weight: 700; padding: 0 2px;">&times;</button>
        </span>`;
      }).join('');

      rosterBadgesList.querySelectorAll('[data-del-worker]').forEach(btn => {
        btn.addEventListener('click', async (e) => {
          const name = e.currentTarget.getAttribute('data-del-worker');
          const ok = await confirmDialog({
            title: 'Remove Worker?',
            message: `Remove "${name}" from the worker roster?`,
            confirmText: 'Remove',
            danger: true,
          });
          if (ok) {
            await deleteWorkerFromRoster(name);
          }
        });
      });
    }

    if (trailerBadgesList) {
      trailerBadgesList.innerHTML = trailers.map(t => {
        return `<span style="display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; background: white; border: 1px solid var(--border); border-radius: 20px; font-size: 0.82rem; font-weight: 600; color: var(--brand-navy);">
          ${escapeHtml(t)}
          <button type="button" data-del-trailer="${escapeHtml(t)}" style="background: none; border: none; cursor: pointer; color: #ef4444; font-weight: 700; padding: 0 2px;" title="Remove trailer">&times;</button>
        </span>`;
      }).join('');

      trailerBadgesList.querySelectorAll('[data-del-trailer]').forEach(btn => {
        btn.addEventListener('click', async (e) => {
          const tab = e.currentTarget.getAttribute('data-del-trailer');
          const ok = await confirmDialog({
            title: 'Remove Trailer Tab?',
            message: `Remove "${tab}" from configured trailer tabs?`,
            confirmText: 'Remove',
            danger: true,
          });
          if (ok) {
            await deleteTrailerTab(tab);
          }
        });
      });
    }
  }

  if (btnAddWorkerBtn && inputNewWorkerName) {
    btnAddWorkerBtn.addEventListener('click', async () => {
      const name = inputNewWorkerName.value.trim();
      if (!name) return;
      try {
        const res = await fetch('/api/workers', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name })
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
          activeWorkers = data.workers || [];
          inputNewWorkerName.value = '';
          renderWorkerChips(activeWorkers);
          renderRosterManager();
          showToast(`✓ Added ${name} to team roster!`);
        } else {
          showToast(data.message || 'Could not add worker', 'error');
        }
      } catch (err) {
        showToast('Network error adding worker', 'error');
      }
    });
    inputNewWorkerName.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        btnAddWorkerBtn.click();
      }
    });
  }

  async function deleteWorkerFromRoster(name) {
    try {
      const res = await fetch('/api/workers', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name })
      });
      const data = await res.json();
      if (res.ok && data.status === 'success') {
        activeWorkers = data.workers || [];
        renderWorkerChips(activeWorkers);
        renderRosterManager();
        showToast(`✓ Removed ${name} from roster`);
      } else {
        showToast(data.message || 'Could not remove worker', 'error');
      }
    } catch (err) {
      showToast('Network error removing worker', 'error');
    }
  }

  async function createTrailerTab(rawName) {
    const cart_id = String(rawName || '').trim();
    if (!cart_id) return;
    try {
      const res = await fetch('/api/carts/tabs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cart_id })
      });
      const data = await res.json();
      if (res.ok && data.status === 'success') {
        configuredCartTabs = data.cart_tabs || [];
        populateCartSelects();
        renderRosterManager();
        loadCartSummaries();
        switchCartTab(data.cart_id);
        showToast(`✓ Created trailer tab ${data.cart_id}!`);
      } else {
        showToast(data.message || 'Could not create trailer tab', 'error');
      }
    } catch (err) {
      showToast('Network error creating trailer tab', 'error');
    }
  }

  if (btnAddTrailerBtn && inputNewTrailerName) {
    btnAddTrailerBtn.addEventListener('click', async () => {
      const name = inputNewTrailerName.value.trim();
      if (!name) return;
      await createTrailerTab(name);
      inputNewTrailerName.value = '';
    });
    inputNewTrailerName.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        btnAddTrailerBtn.click();
      }
    });
  }

  let isPromptingTrailerTab = false;
  async function quickAddTrailerTabPrompt(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (isPromptingTrailerTab) return;
    isPromptingTrailerTab = true;
    try {
      const promptName = await promptDialog({
        title: 'New Food Cart / Trailer Tab',
        message: 'Enter the trailer number or tab name (e.g. FC131 or Special Build):',
        placeholder: 'e.g. FC131',
        confirmText: 'Add Trailer',
      });
      if (promptName && promptName.trim()) {
        await createTrailerTab(promptName.trim());
      }
    } finally {
      setTimeout(() => { isPromptingTrailerTab = false; }, 250);
    }
  }
  window.quickAddTrailerTabPrompt = quickAddTrailerTabPrompt;

  if (btnQuickAddTrailerTab) {
    btnQuickAddTrailerTab.addEventListener('click', quickAddTrailerTabPrompt);
  }

  async function deleteTrailerTab(tabName) {
    try {
      const res = await fetch('/api/carts/tabs', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cart_id: tabName })
      });
      const data = await res.json();
      if (res.ok && data.status === 'success') {
        configuredCartTabs = data.cart_tabs || [];
        populateCartSelects();
        renderRosterManager();
        loadCartSummaries();
        if (activeCartTab === tabName) {
          switchCartTab(configuredCartTabs[0] || 'FC127');
        }
        showToast(`✓ Removed trailer tab ${tabName}`);
      } else {
        showToast(data.message || 'Could not remove trailer tab', 'error');
      }
    } catch (err) {
      showToast('Network error removing trailer tab', 'error');
    }
  }

  // ==========================================
  // 13. Feedback & Daily Notes for Dale
  // ==========================================
  const feedbackModal = document.getElementById('feedbackModal');
  const btnOpenFeedbackModal = document.getElementById('btnOpenFeedbackModal');
  const btnCloseFeedbackModal = document.getElementById('btnCloseFeedbackModal');
  const btnCancelFeedbackModal = document.getElementById('btnCancelFeedbackModal');
  const btnSaveFeedbackOnly = document.getElementById('btnSaveFeedbackOnly');
  const btnSendFeedbackEmail = document.getElementById('btnSendFeedbackEmail');
  const feedbackSender = document.getElementById('feedbackSender');
  const feedbackSubject = document.getElementById('feedbackSubject');
  const feedbackMessage = document.getElementById('feedbackMessage');

  let lastFeedbackOpenTime = 0;
  function openFeedbackModal(e) {
    if (e && e.preventDefault) e.preventDefault();
    const now = Date.now();
    if (now - lastFeedbackOpenTime < 300) return;
    lastFeedbackOpenTime = now;

    if (feedbackModal) {
      feedbackModal.classList.remove('hidden');
      if (feedbackMessage) feedbackMessage.focus();
    }
  }
  window.openFeedbackModal = openFeedbackModal;

  function closeFeedbackModal() {
    if (feedbackModal) feedbackModal.classList.add('hidden');
  }
  window.closeFeedbackModal = closeFeedbackModal;

  if (btnOpenFeedbackModal) btnOpenFeedbackModal.addEventListener('click', openFeedbackModal);
  if (btnCloseFeedbackModal) btnCloseFeedbackModal.addEventListener('click', closeFeedbackModal);
  if (btnCancelFeedbackModal) btnCancelFeedbackModal.addEventListener('click', closeFeedbackModal);

  async function submitFeedback(sendEmail) {
    const author = (feedbackSender ? feedbackSender.value : 'Elijah').trim() || 'Elijah';
    const subject = (feedbackSubject ? feedbackSubject.value : 'AFCR Timesheet Notes').trim() || 'AFCR Timesheet Notes';
    const message = (feedbackMessage ? feedbackMessage.value : '').trim();

    if (!message) {
      showToast('Please enter your notes or feedback before sending.', 'error');
      if (feedbackMessage) feedbackMessage.focus();
      return;
    }

    const fullMessage = `Subject: ${subject}\n\n${message}`;

    // 1. Always save a copy to the server logs
    try {
      await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ author, message: fullMessage })
      });
    } catch (err) {
      console.warn('Feedback server save warning:', err);
    }

    // 2. If email requested, open email client to dalefaubion@gmail.com
    if (sendEmail) {
      const emailTo = 'dalefaubion@gmail.com';
      const emailSubject = encodeURIComponent(`[AFCR Notes] ${subject} (from ${author})`);
      const emailBody = encodeURIComponent(
        `Hi Dale,\n\nHere are timesheet / cart notes from ${author}:\n\n` +
        `----------------------------------------\n` +
        `${message}\n` +
        `----------------------------------------\n\n` +
        `Sent from AFCR Timesheet Portal (${new Date().toLocaleString()})`
      );

      const mailtoUrl = `mailto:${emailTo}?subject=${emailSubject}&body=${emailBody}`;

      // Try opening mailto link
      window.location.href = mailtoUrl;

      showToast(`✉️ Email opened for Dale! (and note saved locally)`);
    } else {
      showToast(`💾 Note saved to server for Dale!`);
    }

    if (feedbackMessage) feedbackMessage.value = '';
    closeFeedbackModal();
  }

  if (btnSaveFeedbackOnly) {
    btnSaveFeedbackOnly.addEventListener('click', () => submitFeedback(false));
  }
  if (btnSendFeedbackEmail) {
    btnSendFeedbackEmail.addEventListener('click', () => submitFeedback(true));
  }

  // ==========================================
  // Clear All Test Entries Handler (Req 1)
  // ==========================================
  const btnClearAllEntries = document.getElementById('btnClearAllEntries');
  if (btnClearAllEntries) {
    btnClearAllEntries.addEventListener('click', async () => {
      const confirmed = await confirmDialog({
        title: 'Clear All Test Entries?',
        message:
          'This will clear all logged timesheet rows across ALL cart tabs so you can start fresh with production entries.\n\n' +
          'A timestamped backup CSV will be saved automatically to AFCR_Scans/Exports/.',
        confirmText: 'Clear All Entries',
        danger: true,
      });
      if (!confirmed) return;

      btnClearAllEntries.disabled = true;
      btnClearAllEntries.textContent = "Clearing & Backing Up...";

      try {
        const resp = await fetch('/api/admin/clear-entries', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' }
        });
        const data = await resp.json();
        if (resp.ok && data.status === 'success') {
          showToast(
            `✓ Cleared all entries across ${data.cleared_tabs ? data.cleared_tabs.length : 'all'} tabs (backup: ${data.backup_name || 'saved'})`,
            'success',
            5000
          );
          loadCartSummaries();
          if (activeCartTab === '__ALL__') {
            loadAuditLog();
          } else if (activeCartTab) {
            loadCartData(activeCartTab);
          }
        } else {
          showToast(data.message || 'Failed to clear entries.', 'error');
        }
      } catch (err) {
        showToast('Network Error: ' + err.message, 'error');
      } finally {
        btnClearAllEntries.disabled = false;
        btnClearAllEntries.innerHTML = `
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" style="width: 16px; height: 16px; margin-right: 6px;">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
          Clear All Test Entries (Start Fresh)
        `;
      }
    });
  }

  // escapeHtml provided by AFCRUtils (ui_helpers.js)
});

// ==========================================
// AI Vision & OCR Settings Modal Logic
// ==========================================
const aiSettingsModal = document.getElementById('aiSettingsModal');
const btnOpenAiSettings = document.getElementById('btnOpenAiSettings');
const scanAiBadge = document.getElementById('scanAiBadge');
const btnCloseAiModal = document.getElementById('btnCloseAiModal');
const btnCloseAiModalBtn = document.getElementById('btnCloseAiModalBtn');
const engineCloud = document.getElementById('engineCloud');
const engineLocal = document.getElementById('engineLocal');
const lblEngineCloud = document.getElementById('lblEngineCloud');
const lblEngineLocal = document.getElementById('lblEngineLocal');
const geminiConfigSection = document.getElementById('geminiConfigSection');
const inputGeminiApiKey = document.getElementById('inputGeminiApiKey');
const btnToggleApiKeyVisibility = document.getElementById('btnToggleApiKeyVisibility');
const selectGeminiModel = document.getElementById('selectGeminiModel');
const btnTestGeminiKey = document.getElementById('btnTestGeminiKey');
const aiTestFeedback = document.getElementById('aiTestFeedback');
const btnSaveAiSettings = document.getElementById('btnSaveAiSettings');

function updateEngineRadioVisuals() {
  if (engineCloud && engineCloud.checked) {
    if (lblEngineCloud) {
      lblEngineCloud.style.borderColor = '#3b82f6';
      lblEngineCloud.style.background = '#eff6ff';
    }
    if (lblEngineLocal) {
      lblEngineLocal.style.borderColor = '#d1d5db';
      lblEngineLocal.style.background = '#f9fafb';
    }
    if (geminiConfigSection) geminiConfigSection.style.opacity = '1';
  } else {
    if (lblEngineLocal) {
      lblEngineLocal.style.borderColor = '#3b82f6';
      lblEngineLocal.style.background = '#eff6ff';
    }
    if (lblEngineCloud) {
      lblEngineCloud.style.borderColor = '#d1d5db';
      lblEngineCloud.style.background = '#f9fafb';
    }
  }
}

if (engineCloud) engineCloud.addEventListener('change', updateEngineRadioVisuals);
if (engineLocal) engineLocal.addEventListener('change', updateEngineRadioVisuals);

if (btnToggleApiKeyVisibility && inputGeminiApiKey) {
  btnToggleApiKeyVisibility.addEventListener('click', () => {
    if (inputGeminiApiKey.type === 'password') {
      inputGeminiApiKey.type = 'text';
      btnToggleApiKeyVisibility.textContent = '🔒';
    } else {
      inputGeminiApiKey.type = 'password';
      btnToggleApiKeyVisibility.textContent = '👁️';
    }
  });
}

async function openAiSettingsModal() {
  if (!aiSettingsModal) return;
  aiSettingsModal.classList.remove('hidden');
  if (aiTestFeedback) aiTestFeedback.style.display = 'none';

  try {
    const resp = await fetch('/api/ai/settings');
    const data = await resp.json();
    if (data.status === 'success') {
      if (data.ocr_engine_type === 'local') {
        if (engineLocal) engineLocal.checked = true;
      } else {
        if (engineCloud) engineCloud.checked = true;
      }
      if (selectGeminiModel && data.gemini_model) {
        selectGeminiModel.value = data.gemini_model;
      }
      if (inputGeminiApiKey) {
        if (data.gemini_api_key_set) {
          inputGeminiApiKey.placeholder = `Configured (${data.gemini_api_key_masked}) — enter new key to replace`;
          inputGeminiApiKey.value = '';
        } else {
          inputGeminiApiKey.placeholder = 'Paste your API key here (AIzaSy...)';
          inputGeminiApiKey.value = '';
        }
      }
      updateEngineRadioVisuals();
    }
  } catch (err) {
    console.warn("Failed to load AI settings:", err);
  }
}

function closeAiSettingsModal() {
  if (aiSettingsModal) aiSettingsModal.classList.add('hidden');
}

if (btnOpenAiSettings) btnOpenAiSettings.addEventListener('click', openAiSettingsModal);
if (scanAiBadge) scanAiBadge.addEventListener('click', openAiSettingsModal);
if (btnCloseAiModal) btnCloseAiModal.addEventListener('click', closeAiSettingsModal);
if (btnCloseAiModalBtn) btnCloseAiModalBtn.addEventListener('click', closeAiSettingsModal);

if (btnTestGeminiKey) {
  btnTestGeminiKey.addEventListener('click', async () => {
    const keyVal = inputGeminiApiKey ? inputGeminiApiKey.value.trim() : '';
    const modelVal = selectGeminiModel ? selectGeminiModel.value : 'gemini-4-hydrogen';

    btnTestGeminiKey.disabled = true;
    btnTestGeminiKey.textContent = 'Testing connection...';
    if (aiTestFeedback) {
      aiTestFeedback.style.display = 'block';
      aiTestFeedback.style.background = '#f3f4f6';
      aiTestFeedback.style.color = '#374151';
      aiTestFeedback.textContent = 'Contacting Google Gemini API...';
    }

    try {
      const resp = await fetch('/api/ai/test-key', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ gemini_api_key: keyVal, gemini_model: modelVal })
      });
      const resData = await resp.json();
      if (resp.ok && resData.status === 'success') {
        if (aiTestFeedback) {
          aiTestFeedback.style.background = '#ecfdf5';
          aiTestFeedback.style.color = '#065f46';
          aiTestFeedback.innerHTML = `<strong>✅ Success:</strong> ${resData.message}`;
        }
      } else {
        if (aiTestFeedback) {
          aiTestFeedback.style.background = '#fef2f2';
          aiTestFeedback.style.color = '#991b1b';
          aiTestFeedback.innerHTML = `<strong>❌ Connection Failed:</strong> ${resData.message || 'Invalid API key or network error.'}`;
        }
      }
    } catch (err) {
      if (aiTestFeedback) {
        aiTestFeedback.style.background = '#fef2f2';
        aiTestFeedback.style.color = '#991b1b';
        aiTestFeedback.innerHTML = `<strong>❌ Network Error:</strong> ${err.message}`;
      }
    } finally {
      btnTestGeminiKey.disabled = false;
      btnTestGeminiKey.textContent = '🔌 Test Connection';
    }
  });
}

if (btnSaveAiSettings) {
  btnSaveAiSettings.addEventListener('click', async () => {
    const engineVal = (engineLocal && engineLocal.checked) ? 'local' : 'cloud';
    const keyVal = inputGeminiApiKey ? inputGeminiApiKey.value.trim() : '';
    const modelVal = selectGeminiModel ? selectGeminiModel.value : 'gemini-4-hydrogen';

    btnSaveAiSettings.disabled = true;
    btnSaveAiSettings.textContent = 'Saving...';

    try {
      const payload = {
        ocr_engine_type: engineVal,
        gemini_model: modelVal
      };
      if (keyVal) {
        payload.gemini_api_key = keyVal;
      }

      const resp = await fetch('/api/ai/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const resData = await resp.json();

      if (resp.ok && resData.status === 'success') {
        if (selectGeminiModel && resData.gemini_model) {
          selectGeminiModel.value = resData.gemini_model;
        }
        if (scanAiBadge) {
          if (resData.ocr_engine_type === 'cloud' && resData.gemini_api_key_set) {
            scanAiBadge.textContent = '✨ Gemini Vision Active';
            scanAiBadge.style.background = '#dbeafe';
            scanAiBadge.style.color = '#1e40af';
          } else if (resData.ocr_engine_type === 'cloud') {
            scanAiBadge.textContent = '⚠️ Gemini Key Needed';
            scanAiBadge.style.background = '#fef3c7';
            scanAiBadge.style.color = '#92400e';
          } else {
            scanAiBadge.textContent = '⚙️ Offline RapidOCR';
            scanAiBadge.style.background = '#f3f4f6';
            scanAiBadge.style.color = '#4b5563';
          }
        }
        closeAiSettingsModal();
        showToast('AI Vision settings saved successfully!', 'success');
      } else {
        showToast('Failed to save settings: ' + (resData.message || 'Unknown error'), 'error');
      }
    } catch (err) {
      showToast('Error saving settings: ' + err.message, 'error');
    } finally {
      btnSaveAiSettings.disabled = false;
      btnSaveAiSettings.textContent = 'Save Settings';
    }
  });
}

/**
 * Shared UI, formatting, lifecycle, dialog, image-viewer, and log helpers for AFCR Manager Dashboard.
 */
(function (global) {
  function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function getTodayFormatted() {
    const now = new Date();
    const mm = String(now.getMonth() + 1).padStart(2, '0');
    const dd = String(now.getDate()).padStart(2, '0');
    const yyyy = now.getFullYear();
    return `${mm}/${dd}/${yyyy}`;
  }

  function parseToMinutes(s) {
    if (!s) return null;
    const normalized = String(s).toLowerCase().replace(/\s+/g, '');
    const isPm = normalized.includes('pm') || (normalized.includes('p') && !normalized.includes('am'));
    const isAm = normalized.includes('am');
    const clean = normalized.replace(/[^0-9:]/g, '');
    if (!clean) return null;

    let hrs = 0;
    let mins = 0;
    if (clean.includes(':')) {
      const p = clean.split(':');
      hrs = parseInt(p[0], 10) || 0;
      mins = parseInt(p[1], 10) || 0;
    } else if (clean.length >= 3) {
      hrs = parseInt(clean.slice(0, -2), 10) || 0;
      mins = parseInt(clean.slice(-2), 10) || 0;
    } else {
      hrs = parseInt(clean, 10) || 0;
    }

    if (!isPm && !isAm) {
      if (hrs === 12 || (hrs >= 1 && hrs <= 5)) hrs += 12;
    } else {
      if (isPm && hrs < 12) hrs += 12;
      if (isAm && hrs === 12) hrs = 0;
    }
    return hrs * 60 + mins;
  }

  function calculateDuration(tInStr, tOutStr) {
    const inMin = parseToMinutes(tInStr);
    const outMin = parseToMinutes(tOutStr);
    if (inMin === null || outMin === null) return '0:00:00';

    let diff = outMin - inMin;
    if (diff < 0 && outMin < 720) {
      diff = (outMin + 720) - inMin;
    }
    if (diff < 0) diff += 1440;

    const hrs = Math.floor(diff / 60);
    const mins = diff % 60;
    return `${hrs}:${String(mins).padStart(2, '0')}:00`;
  }

  function parseSheetDate(dateStr) {
    if (!dateStr) return null;
    const s = String(dateStr).trim();
    const m = s.match(/^(\d{1,2})[\/\-](\d{1,2})(?:[\/\-](\d{2,4}))?$/);
    if (!m) {
      const parsed = new Date(s);
      return Number.isNaN(parsed.getTime()) ? null : new Date(parsed.getFullYear(), parsed.getMonth(), parsed.getDate());
    }
    const mm = parseInt(m[1], 10) - 1;
    const dd = parseInt(m[2], 10);
    let yy = m[3] ? parseInt(m[3], 10) : new Date().getFullYear();
    if (yy < 100) yy += 2000;
    return new Date(yy, mm, dd);
  }

  function matchesDateRange(dateStr, rangeKey) {
    if (!rangeKey) return true;
    const d = parseSheetDate(dateStr);
    if (!d) return false;
    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const diffDays = Math.floor((today.getTime() - d.getTime()) / 86400000);
    if (rangeKey === 'today') return diffDays === 0;
    if (rangeKey === '7d') return diffDays >= 0 && diffDays <= 7;
    return true;
  }

  function showToast(message, type = 'success', durationMs = 3500) {
    const toastContainer = document.getElementById('toastContainer');
    if (!toastContainer) return;
    const toast = document.createElement('div');
    toast.className = `app-toast ${type}`;
    const icon = type === 'success' ? '✓' : type === 'info' ? 'ℹ️' : '⚠️';
    toast.innerHTML = `<span>${icon}</span> <span>${escapeHtml(message)}</span>`;
    toastContainer.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(10px)';
      setTimeout(() => toast.remove(), 300);
    }, durationMs);
  }

  function confirmDialog({
    title = 'Confirm Action',
    message = '',
    confirmText = 'Confirm',
    danger = false,
  } = {}) {
    return new Promise((resolve) => {
      const modal = document.getElementById('appConfirmModal');
      const titleEl = document.getElementById('appConfirmTitle');
      const msgEl = document.getElementById('appConfirmMessage');
      const btnAccept = document.getElementById('btnAcceptConfirmModal');
      const btnCancel = document.getElementById('btnCancelConfirmModal');
      const btnClose = document.getElementById('btnCloseConfirmModal');

      if (!modal || !btnAccept || !btnCancel) {
        resolve(window.confirm(message));
        return;
      }

      if (titleEl) titleEl.textContent = title;
      if (msgEl) msgEl.textContent = message;
      btnAccept.textContent = confirmText;
      btnAccept.className = danger ? 'btn btn-danger' : 'btn btn-primary';
      modal.classList.remove('hidden');

      let settled = false;
      function finish(result) {
        if (settled) return;
        settled = true;
        modal.classList.add('hidden');
        btnAccept.removeEventListener('click', onAccept);
        btnCancel.removeEventListener('click', onCancel);
        if (btnClose) btnClose.removeEventListener('click', onCancel);
        modal.removeEventListener('click', onBackdrop);
        document.removeEventListener('keydown', onKey);
        resolve(result);
      }
      function onAccept() { finish(true); }
      function onCancel() { finish(false); }
      function onBackdrop(e) { if (e.target === modal) finish(false); }
      function onKey(e) {
        if (e.key === 'Escape') finish(false);
        else if (e.key === 'Enter') { e.preventDefault(); finish(true); }
      }

      btnAccept.addEventListener('click', onAccept);
      btnCancel.addEventListener('click', onCancel);
      if (btnClose) btnClose.addEventListener('click', onCancel);
      modal.addEventListener('click', onBackdrop);
      document.addEventListener('keydown', onKey);
      btnAccept.focus();
    });
  }

  function promptDialog({
    title = 'Enter Value',
    message = '',
    placeholder = '',
    defaultValue = '',
    confirmText = 'Create',
  } = {}) {
    return new Promise((resolve) => {
      const modal = document.getElementById('appPromptModal');
      const titleEl = document.getElementById('appPromptTitle');
      const msgEl = document.getElementById('appPromptMessage');
      const inputEl = document.getElementById('appPromptInput');
      const btnAccept = document.getElementById('btnAcceptPromptModal');
      const btnCancel = document.getElementById('btnCancelPromptModal');
      const btnClose = document.getElementById('btnClosePromptModal');

      if (!modal || !inputEl || !btnAccept || !btnCancel) {
        resolve(window.prompt(message, defaultValue));
        return;
      }

      if (titleEl) titleEl.textContent = title;
      if (msgEl) msgEl.textContent = message;
      inputEl.placeholder = placeholder;
      inputEl.value = defaultValue;
      btnAccept.textContent = confirmText;
      modal.classList.remove('hidden');

      let settled = false;
      function finish(val) {
        if (settled) return;
        settled = true;
        modal.classList.add('hidden');
        btnAccept.removeEventListener('click', onAccept);
        btnCancel.removeEventListener('click', onCancel);
        if (btnClose) btnClose.removeEventListener('click', onCancel);
        modal.removeEventListener('click', onBackdrop);
        inputEl.removeEventListener('keydown', onInputKey);
        resolve(val);
      }
      function onAccept() { finish(inputEl.value); }
      function onCancel() { finish(null); }
      function onBackdrop(e) { if (e.target === modal) finish(null); }
      function onInputKey(e) {
        if (e.key === 'Enter') { e.preventDefault(); finish(inputEl.value); }
        else if (e.key === 'Escape') { e.preventDefault(); finish(null); }
      }

      btnAccept.addEventListener('click', onAccept);
      btnCancel.addEventListener('click', onCancel);
      if (btnClose) btnClose.addEventListener('click', onCancel);
      modal.addEventListener('click', onBackdrop);
      inputEl.addEventListener('keydown', onInputKey);
      setTimeout(() => { inputEl.focus(); inputEl.select(); }, 30);
    });
  }

  // Modal Image Zoom & Rotate State
  let imgScale = 1.0;
  let imgRotation = 0;

  function applyModalImageTransform() {
    const previewImg = document.getElementById('modalImgPreview');
    const zoomLabel = document.getElementById('imgZoomLabel');
    if (!previewImg || !previewImg.parentElement) return;

    const wrapper = previewImg.parentElement;
    if (imgScale > 1.01) {
      wrapper.classList.add('zoomed');
      previewImg.style.width = `${Math.round(imgScale * 100)}%`;
      previewImg.style.maxHeight = 'none';
      previewImg.style.height = 'auto';
    } else {
      wrapper.classList.remove('zoomed');
      previewImg.style.width = `${Math.round(imgScale * 100)}%`;
      previewImg.style.maxHeight = '';
      previewImg.style.height = '';
    }
    previewImg.style.transform = imgRotation ? `rotate(${imgRotation}deg)` : '';
    if (zoomLabel) zoomLabel.textContent = `${Math.round(imgScale * 100)}%`;
  }

  function resetModalImageView() {
    imgScale = 1.0;
    imgRotation = 0;
    applyModalImageTransform();
  }

  // Close open modals cleanly on Escape key & '?' for shortcuts modal
  document.addEventListener('keydown', (e) => {
    const activeTag = document.activeElement ? document.activeElement.tagName : '';
    const isTyping = ['INPUT', 'TEXTAREA', 'SELECT'].includes(activeTag);

    if (e.key === '?' && !isTyping) {
      const sm = document.getElementById('shortcutsModal');
      if (sm) {
        e.preventDefault();
        sm.classList.toggle('hidden');
      }
      return;
    }

    if (e.key !== 'Escape') return;
    const confirmModal = document.getElementById('appConfirmModal');
    const promptModal = document.getElementById('appPromptModal');
    if ((confirmModal && !confirmModal.classList.contains('hidden')) ||
        (promptModal && !promptModal.classList.contains('hidden'))) {
      return;
    }
    const openModals = document.querySelectorAll('.modal-backdrop:not(.hidden)');
    if (openModals.length > 0) {
      openModals.forEach((modal) => modal.classList.add('hidden'));
    }
  });

  // Server heartbeat + Red-X shutdown fallback beacon
  let heartbeatTimer = null;
  function startLifecycleHeartbeat() {
    if (heartbeatTimer) return;
    heartbeatTimer = setInterval(() => {
      fetch('/api/app/heartbeat', { method: 'POST', keepalive: true }).catch(() => {});
    }, 10000);
  }

  window.addEventListener('pagehide', () => {
    if (navigator.sendBeacon) {
      navigator.sendBeacon('/api/app/window-closed');
    }
  });

  // In-App Logs Viewer Modal
  async function loadAppLogs() {
    const pre = document.getElementById('logsOutputPre');
    const meta = document.getElementById('logsMetaText');
    const fltEl = document.getElementById('logsFilterSelect');
    const filter = fltEl ? fltEl.value : '';
    if (pre) pre.textContent = 'Loading logs...';

    try {
      const res = await fetch(`/api/logs?limit=250&filter=${encodeURIComponent(filter)}`);
      const data = await res.json();
      if (!res.ok || data.status !== 'success') {
        if (pre) pre.textContent = 'Could not load logs.';
        return;
      }
      if (meta) {
        meta.textContent = `${data.log_file || 'afcr_app.log'} (${data.size_kb ?? 0} KB • showing ${data.lines.length} of ${data.total_lines} lines)`;
      }
      if (pre) {
        pre.textContent = data.lines.length > 0 ? data.lines.join('\n') : '(No log entries matching this filter yet.)';
        pre.scrollTop = pre.scrollHeight;
      }
    } catch (err) {
      if (pre) pre.textContent = `Failed to load logs: ${err.message}`;
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    startLifecycleHeartbeat();

    // Backdrop click-to-close on secondary/settings modals (keeps multi-row edit modals safe)
    const backdropCloseIds = [
      'googleSettingsModal',
      'aiSettingsModal',
      'taskCodesModal',
      'teamTrailersModal',
      'feedbackModal',
      'appLogsModal',
      'shortcutsModal',
      'editRowModal',
      'quickAddRowModal',
    ];
    backdropCloseIds.forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener('click', (e) => {
          if (e.target === el) el.classList.add('hidden');
        });
      }
    });

    // Image Zoom & Rotate Controls
    const previewImg = document.getElementById('modalImgPreview');
    const btnZoomOut = document.getElementById('btnImgZoomOut');
    const btnZoomIn = document.getElementById('btnImgZoomIn');
    const btnRotateLeft = document.getElementById('btnImgRotateLeft');
    const btnRotateRight = document.getElementById('btnImgRotateRight');
    const btnZoomReset = document.getElementById('btnImgZoomReset');

    if (previewImg && previewImg.parentElement) {
      previewImg.addEventListener('click', () => {
        imgScale = imgScale > 1.05 ? 1.0 : 1.75;
        applyModalImageTransform();
      });
      const verifyModal = document.getElementById('desktopVerifyModal');
      if (verifyModal && typeof MutationObserver !== 'undefined') {
        new MutationObserver(() => {
          if (verifyModal.classList.contains('hidden')) {
            resetModalImageView();
          }
        }).observe(verifyModal, { attributes: true, attributeFilter: ['class'] });
      }
    }
    if (btnZoomOut) {
      btnZoomOut.addEventListener('click', () => {
        imgScale = Math.max(0.75, +(imgScale - 0.25).toFixed(2));
        applyModalImageTransform();
      });
    }
    if (btnZoomIn) {
      btnZoomIn.addEventListener('click', () => {
        imgScale = Math.min(3.0, +(imgScale + 0.25).toFixed(2));
        applyModalImageTransform();
      });
    }
    if (btnRotateLeft) {
      btnRotateLeft.addEventListener('click', () => {
        imgRotation = (imgRotation - 90 + 360) % 360;
        applyModalImageTransform();
      });
    }
    if (btnRotateRight) {
      btnRotateRight.addEventListener('click', () => {
        imgRotation = (imgRotation + 90) % 360;
        applyModalImageTransform();
      });
    }
    if (btnZoomReset) {
      btnZoomReset.addEventListener('click', resetModalImageView);
    }

    // Shortcuts Modal Wiring
    const shortcutsModal = document.getElementById('shortcutsModal');
    const btnOpenShortcutsModal = document.getElementById('btnOpenShortcutsModal');
    const btnCloseShortcutsModal = document.getElementById('btnCloseShortcutsModal');
    const btnCloseShortcutsModalBottom = document.getElementById('btnCloseShortcutsModalBottom');
    if (btnOpenShortcutsModal && shortcutsModal) {
      btnOpenShortcutsModal.addEventListener('click', () => shortcutsModal.classList.remove('hidden'));
    }
    if (btnCloseShortcutsModal && shortcutsModal) {
      btnCloseShortcutsModal.addEventListener('click', () => shortcutsModal.classList.add('hidden'));
    }
    if (btnCloseShortcutsModalBottom && shortcutsModal) {
      btnCloseShortcutsModalBottom.addEventListener('click', () => shortcutsModal.classList.add('hidden'));
    }

    // Search filter clear button + Escape-to-clear
    const filterInput = document.getElementById('cartFilterSearch');
    const btnClearFilter = document.getElementById('btnClearCartFilter');
    if (filterInput && btnClearFilter) {
      const syncClearBtn = () => {
        btnClearFilter.classList.toggle('hidden', !filterInput.value);
      };
      filterInput.addEventListener('input', syncClearBtn);
      filterInput.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && filterInput.value) {
          e.stopPropagation();
          filterInput.value = '';
          syncClearBtn();
          filterInput.dispatchEvent(new Event('input'));
        }
      });
      btnClearFilter.addEventListener('click', () => {
        filterInput.value = '';
        syncClearBtn();
        filterInput.dispatchEvent(new Event('input'));
        filterInput.focus();
      });
    }

    // App Logs modal wiring
    const appLogsModal = document.getElementById('appLogsModal');
    const btnOpenLogsModal = document.getElementById('btnOpenLogsModal');
    const btnCloseLogsModal = document.getElementById('btnCloseLogsModal');
    const btnCloseLogsModalBottom = document.getElementById('btnCloseLogsModalBottom');
    const btnRefreshLogs = document.getElementById('btnRefreshLogs');
    const btnCopyLogs = document.getElementById('btnCopyLogs');
    const btnClearLogs = document.getElementById('btnClearLogs');
    const logsFilterSelect = document.getElementById('logsFilterSelect');

    function openLogs() {
      if (!appLogsModal) return;
      appLogsModal.classList.remove('hidden');
      loadAppLogs();
    }
    function closeLogs() {
      if (appLogsModal) appLogsModal.classList.add('hidden');
    }

    if (btnOpenLogsModal) btnOpenLogsModal.addEventListener('click', openLogs);
    if (btnCloseLogsModal) btnCloseLogsModal.addEventListener('click', closeLogs);
    if (btnCloseLogsModalBottom) btnCloseLogsModalBottom.addEventListener('click', closeLogs);
    if (btnRefreshLogs) btnRefreshLogs.addEventListener('click', loadAppLogs);
    if (logsFilterSelect) logsFilterSelect.addEventListener('change', loadAppLogs);

    if (btnCopyLogs) {
      btnCopyLogs.addEventListener('click', async () => {
        const pre = document.getElementById('logsOutputPre');
        const text = pre ? pre.textContent : '';
        try {
          await navigator.clipboard.writeText(text);
          showToast('Logs copied to clipboard!', 'success');
        } catch {
          showToast('Could not copy logs automatically.', 'error');
        }
      });
    }

    if (btnClearLogs) {
      btnClearLogs.addEventListener('click', async () => {
        const ok = await confirmDialog({
          title: 'Clear Application Logs?',
          message: 'This will empty the active afcr_app.log file.',
          confirmText: 'Clear Logs',
          danger: true,
        });
        if (!ok) return;
        try {
          const res = await fetch('/api/logs/clear', { method: 'POST' });
          if (res.ok) {
            showToast('Log file cleared.', 'success');
            loadAppLogs();
          }
        } catch {
          showToast('Could not clear log file.', 'error');
        }
      });
    }
  });

  global.AFCRUtils = {
    escapeHtml,
    getTodayFormatted,
    calculateDuration,
    parseSheetDate,
    matchesDateRange,
    showToast,
    confirmDialog,
    promptDialog,
    loadAppLogs,
    resetModalImageView,
  };
})(window);

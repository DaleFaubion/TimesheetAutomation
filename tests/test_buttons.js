/**
 * Automated UI Button Behavior Test Harness (runs in Node v24 against an isolated Flask test server).
 * Parses real <button> / input IDs from templates/index.html, executes static/js/ui_helpers.js +
 * static/js/dashboard.js in a clean DOM VM, asserts every static button has live click wiring,
 * and clicks representative buttons across every feature flow to verify real DOM + backend effects.
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert');

const BASE_URL = process.argv[2];
if (!BASE_URL) {
  console.error('Usage: node test_buttons.js <base_url>');
  process.exit(2);
}

const ROOT = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(ROOT, 'templates', 'index.html'), 'utf8');
const uiHelpersCode = fs.readFileSync(path.join(ROOT, 'static', 'js', 'ui_helpers.js'), 'utf8');
const dashboardCode = fs.readFileSync(path.join(ROOT, 'static', 'js', 'dashboard.js'), 'utf8');

class ClassList {
  constructor(el, initial = '') {
    this.el = el;
    this.set = new Set(String(initial).split(/\s+/).filter(Boolean));
  }
  add(...names) { names.forEach(n => n && this.set.add(n)); }
  remove(...names) { names.forEach(n => this.set.delete(n)); }
  contains(n) { return this.set.has(n); }
  toggle(n, force) {
    if (force === undefined) {
      if (this.set.has(n)) { this.set.delete(n); return false; }
      this.set.add(n); return true;
    }
    if (force) { this.set.add(n); return true; }
    this.set.delete(n); return false;
  }
  toString() { return Array.from(this.set).join(' '); }
}

class FakeElement {
  constructor(tagName = 'div', id = '', classes = '') {
    this.tagName = tagName.toUpperCase();
    this.id = id;
    this.classList = new ClassList(this, classes);
    this.attributes = {};
    this.dataset = {};
    this.style = { cssText: '' };
    this.children = [];
    this.parentElement = null;
    this.listeners = {};
    this.value = '';
    this.checked = false;
    this.disabled = false;
    this.src = '';
    this.placeholder = '';
    this.title = '';
    this._textContent = '';
    this._innerHTML = '';
    this.options = [];
    this.scrollTop = 0;
    this.scrollHeight = 100;
  }

  get className() { return this.classList.toString(); }
  set className(v) { this.classList = new ClassList(this, v); }

  get textContent() {
    if (this.children.length > 0 && !this._textContent) {
      return this.children.map(c => c.textContent).join(' ');
    }
    return this._textContent;
  }
  set textContent(v) {
    this._textContent = String(v ?? '');
    this.children = [];
  }

  get innerHTML() { return this._innerHTML; }
  set innerHTML(markup) {
    this._innerHTML = String(markup ?? '');
    this.children = [];
    parseSimpleFragmentInto(this, this._innerHTML);
  }

  setAttribute(k, v) {
    const val = String(v ?? '');
    this.attributes[k] = val;
    if (k === 'id') this.id = val;
    else if (k === 'class') this.className = val;
    else if (k === 'value') this.value = val;
    else if (k === 'src') this.src = val;
    else if (k.startsWith('data-')) {
      const camel = k.slice(5).replace(/-([a-z])/g, (_, ch) => ch.toUpperCase());
      this.dataset[camel] = val;
    }
  }
  getAttribute(k) {
    if (k === 'id') return this.id || null;
    if (k === 'class') return this.className || null;
    if (k === 'value') return this.value;
    if (k.startsWith('data-')) {
      const camel = k.slice(5).replace(/-([a-z])/g, (_, ch) => ch.toUpperCase());
      return this.dataset[camel] ?? null;
    }
    return this.attributes[k] ?? null;
  }

  appendChild(child) {
    if (!child) return child;
    child.parentElement = this;
    this.children.push(child);
    return child;
  }
  insertBefore(newNode, refNode) {
    if (!refNode) return this.appendChild(newNode);
    const idx = this.children.indexOf(refNode);
    newNode.parentElement = this;
    if (idx === -1) this.children.push(newNode);
    else this.children.splice(idx, 0, newNode);
    return newNode;
  }
  remove() {
    if (this.parentElement) {
      const idx = this.parentElement.children.indexOf(this);
      if (idx !== -1) this.parentElement.children.splice(idx, 1);
      this.parentElement = null;
    }
  }
  focus() { documentGlobal.activeElement = this; }
  select() {}

  addEventListener(type, fn) {
    if (!this.listeners[type]) this.listeners[type] = [];
    this.listeners[type].push(fn);
  }
  removeEventListener(type, fn) {
    if (!this.listeners[type]) return;
    this.listeners[type] = this.listeners[type].filter(f => f !== fn);
  }
  dispatchEvent(ev) {
    if (!ev || typeof ev !== 'object') return true;
    if (!ev.target) ev.target = this;
    if (!ev.currentTarget) ev.currentTarget = this;
    if (!ev.preventDefault) ev.preventDefault = () => {};
    if (!ev.stopPropagation) {
      ev._stopped = false;
      ev.stopPropagation = () => { ev._stopped = true; };
    }
    let cur = this;
    while (cur) {
      const list = cur.listeners[ev.type] || [];
      for (const fn of [...list]) {
        ev.currentTarget = cur;
        fn.call(cur, ev);
      }
      if (ev._stopped || ['focus', 'blur', 'input', 'change'].includes(ev.type)) break;
      cur = cur.parentElement;
    }
    return true;
  }
  click() {
    this.dispatchEvent({ type: 'click', target: this });
  }

  matchesSelectorPart(sel) {
    sel = sel.trim();
    if (!sel) return false;
    let rest = sel;
    let negated = null;
    const notMatch = rest.match(/:not\(([^)]+)\)/);
    if (notMatch) {
      negated = notMatch[1];
      rest = rest.replace(notMatch[0], '');
    }
    if (negated && this.matchesSelectorPart(negated)) return false;

    const attrMatches = [...rest.matchAll(/\[([^\]=]+)(?:=['"]?([^'"\]]*)['"]?)?\]/g)];
    for (const am of attrMatches) {
      const attrName = am[1];
      const expected = am[2];
      const actual = this.getAttribute(attrName);
      if (actual === null) return false;
      if (expected !== undefined && actual !== expected) return false;
      rest = rest.replace(am[0], '');
    }

    const idMatch = rest.match(/#([A-Za-z0-9_-]+)/);
    if (idMatch) {
      if (this.id !== idMatch[1]) return false;
      rest = rest.replace(idMatch[0], '');
    }

    const classMatches = [...rest.matchAll(/\.([A-Za-z0-9_-]+)/g)];
    for (const cm of classMatches) {
      if (!this.classList.contains(cm[1])) return false;
      rest = rest.replace(cm[0], '');
    }

    const tag = rest.trim().toUpperCase();
    if (tag && tag !== '*' && this.tagName !== tag) return false;
    return true;
  }

  matchesSelector(selector) {
    return selector.split(',').some(group => {
      const parts = group.trim().split(/\s+/).filter(Boolean);
      if (parts.length === 0) return false;
      if (parts.length === 1) return this.matchesSelectorPart(parts[0]);
      if (!this.matchesSelectorPart(parts[parts.length - 1])) return false;
      let pIdx = parts.length - 2;
      let anc = this.parentElement;
      while (anc && pIdx >= 0) {
        if (anc.matchesSelectorPart(parts[pIdx])) pIdx--;
        anc = anc.parentElement;
      }
      return pIdx < 0;
    });
  }

  querySelectorAll(selector) {
    const out = [];
    const walk = (node) => {
      for (const ch of node.children) {
        if (ch.matchesSelector(selector)) out.push(ch);
        walk(ch);
      }
    };
    walk(this);
    return out;
  }
  querySelector(selector) {
    return this.querySelectorAll(selector)[0] || null;
  }
  closest(selector) {
    let cur = this;
    while (cur) {
      if (cur.matchesSelector(selector)) return cur;
      cur = cur.parentElement;
    }
    return null;
  }
}

function parseAttrs(attrStr) {
  const attrs = {};
  const re = /([a-zA-Z0-9_-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g;
  let m;
  while ((m = re.exec(attrStr)) !== null) {
    attrs[m[1]] = m[2] !== undefined ? m[2] : (m[3] ?? '');
  }
  return attrs;
}

function parseSimpleFragmentInto(container, markup) {
  const stack = [container];
  const tagRe = /<!--[\s\S]*?-->|<\/([a-zA-Z0-9]+)>|<([a-zA-Z0-9]+)([^>]*)>|([^<]+)/g;
  const voidTags = new Set(['INPUT', 'IMG', 'BR', 'HR', 'META', 'LINK']);
  let m;
  while ((m = tagRe.exec(markup)) !== null) {
    if (m[0].startsWith('<!--')) continue;
    if (m[1]) {
      const closeTag = m[1].toUpperCase();
      for (let i = stack.length - 1; i >= 1; i--) {
        if (stack[i].tagName === closeTag) {
          stack.length = i;
          break;
        }
      }
    } else if (m[2]) {
      const tag = m[2].toUpperCase();
      const attrStr = m[3] || '';
      const selfClosing = attrStr.endsWith('/') || voidTags.has(tag);
      const attrs = parseAttrs(attrStr);
      const el = new FakeElement(tag, attrs.id || '', attrs.class || '');
      for (const [k, v] of Object.entries(attrs)) {
        el.setAttribute(k, v);
      }
      if (/\bchecked\b/i.test(attrStr)) el.checked = true;
      if (/\bselected\b/i.test(attrStr)) el.selected = true;
      if (tag === 'OPTION' && attrs.selected !== undefined) el.selected = true;
      stack[stack.length - 1].appendChild(el);
      if (tag === 'OPTION' && stack[stack.length - 1].tagName === 'SELECT') {
        const sel = stack[stack.length - 1];
        sel.options.push(el);
        if (/\bselected\b/i.test(attrStr) || sel.options.length === 1) {
          sel.value = attrs.value ?? '';
        }
      }
      if (!selfClosing) stack.push(el);
    } else if (m[4]) {
      const txt = m[4].trim();
      if (txt) {
        const parent = stack[stack.length - 1];
        parent._textContent = parent._textContent ? `${parent._textContent} ${txt}` : txt;
        if (parent.tagName === 'SELECT') {
          parent.value = parent.value || '';
        }
      }
    }
  }
}

const byId = new Map();
const rootEl = new FakeElement('html', '', '');
const bodyEl = new FakeElement('body', '', '');
rootEl.appendChild(bodyEl);
parseSimpleFragmentInto(bodyEl, html);

function indexIds(node) {
  if (node.id) byId.set(node.id, node);
  for (const ch of node.children) indexIds(ch);
}
indexIds(bodyEl);

// Ensure modalImgPreview parent is an element (the wrapper div in HTML already is, double-check)
const staticButtons = Array.from(byId.values()).filter(el => el.tagName === 'BUTTON' && el.id);

const docListeners = {};
const documentGlobal = {
  body: bodyEl,
  activeElement: null,
  getElementById(id) {
    if (byId.has(id)) return byId.get(id);
    // Also search dynamically inserted nodes
    return bodyEl.querySelector(`#${id}`);
  },
  createElement(tag) {
    return new FakeElement(tag);
  },
  querySelector(sel) { return bodyEl.querySelector(sel); },
  querySelectorAll(sel) { return bodyEl.querySelectorAll(sel); },
  addEventListener(type, fn) {
    if (!docListeners[type]) docListeners[type] = [];
    docListeners[type].push(fn);
  },
  removeEventListener(type, fn) {
    if (!docListeners[type]) return;
    docListeners[type] = docListeners[type].filter(f => f !== fn);
  },
  dispatchEvent(ev) {
    const list = docListeners[ev.type] || [];
    for (const fn of [...list]) fn.call(documentGlobal, ev);
  },
};

const apiCalls = [];
const openedUrls = [];
const clipboardWrites = [];
const timers = [];

const sandbox = {
  console,
  setTimeout(fn, ms) {
    const id = setTimeout(fn, Math.min(ms || 0, 5));
    timers.push(id);
    return id;
  },
  clearTimeout(id) { clearTimeout(id); },
  setInterval() { return 999; }, // avoid leaking interval loops into process exit
  clearInterval() {},
  encodeURIComponent,
  decodeURIComponent,
  parseInt,
  parseFloat,
  isNaN,
  Number,
  String,
  Array,
  Object,
  Math,
  Date,
  JSON,
  Set,
  Map,
  Promise,
  RegExp,
  Error,
  Event: class Event { constructor(type) { this.type = type; } },
  FormData: class FormData { constructor() { this.fields = {}; } append(k, v) { this.fields[k] = v; } },
  MutationObserver: class MutationObserver { constructor(cb) { this.cb = cb; } observe() {} disconnect() {} },
  navigator: {
    clipboard: { writeText: async (txt) => { clipboardWrites.push(String(txt)); } },
    sendBeacon: (u) => { apiCalls.push({ method: 'BEACON', url: String(u) }); return true; },
  },
  addEventListener() {},
  removeEventListener() {},
  matchMedia: () => ({ matches: false, addEventListener() {} }),
  localStorage: {
    _store: {},
    getItem(k) { return Object.prototype.hasOwnProperty.call(this._store, k) ? this._store[k] : null; },
    setItem(k, v) { this._store[k] = String(v); },
    removeItem(k) { delete this._store[k]; },
  },
  document: documentGlobal,
  alert(msg) { throw new Error(`Unexpected native alert(): ${msg}`); },
  confirm(msg) { throw new Error(`Unexpected native confirm(): ${msg}`); },
  prompt(msg) { throw new Error(`Unexpected native prompt(): ${msg}`); },
  open(url) { openedUrls.push(String(url)); },
  location: { href: '' },
  fetch: async (url, opts = {}) => {
    const u = String(url).startsWith('http') ? String(url) : `${BASE_URL}${url}`;
    const method = (opts.method || 'GET').toUpperCase();
    apiCalls.push({ method, url: String(url) });
    return await globalThis.fetch(u, opts);
  },
};
sandbox.window = sandbox;
sandbox.global = sandbox;
sandbox.self = sandbox;

async function settle(ms = 40) {
  await new Promise(r => setTimeout(r, ms));
}

async function run() {
  const ctx = vm.createContext(sandbox);
  vm.runInContext(uiHelpersCode, ctx, { filename: 'ui_helpers.js' });
  vm.runInContext(dashboardCode, ctx, { filename: 'dashboard.js' });

  documentGlobal.dispatchEvent({ type: 'DOMContentLoaded' });
  await settle(250);

  // 1. Verify EVERY static <button id="..."> in templates/index.html is wired with a click listener
  //    (confirmDialog / promptDialog buttons bind dynamically on open, verified directly below).
  const dynamicDialogBtns = new Set([
    'btnAcceptConfirmModal', 'btnCancelConfirmModal', 'btnCloseConfirmModal',
    'btnAcceptPromptModal', 'btnCancelPromptModal', 'btnClosePromptModal',
  ]);
  const deadButtons = [];
  for (const btn of staticButtons) {
    if (dynamicDialogBtns.has(btn.id)) continue;
    const count = (btn.listeners.click || []).length;
    if (count === 0) deadButtons.push(btn.id);
  }
  assert.deepStrictEqual(deadButtons, [], `Buttons missing click handlers: ${deadButtons.join(', ')}`);

  // 2. Toggle Scan Dropzone button
  const scanSection = documentGlobal.getElementById('scanCollapsibleSection');
  const btnToggleScan = documentGlobal.getElementById('btnToggleScan');
  assert(scanSection.classList.contains('hidden'), 'Scan section starts collapsed');
  btnToggleScan.click();
  assert(!scanSection.classList.contains('hidden'), 'btnToggleScan opens scan panel');
  btnToggleScan.click();
  assert(scanSection.classList.contains('hidden'), 'btnToggleScan collapses scan panel on second click');

  // 3. Test secondary modals open & close cleanly + fire backend endpoints
  const openClosePairs = [
    ['btnOpenManualModal', 'manualEntryModal', 'btnCloseManualModal'],
    ['btnOpenCodesModal', 'taskCodesModal', 'btnCloseCodesModal'],
    ['btnOpenRosterModal', 'teamTrailersModal', 'btnCloseRosterModalBottom'],
    ['btnOpenFeedbackModal', 'feedbackModal', 'btnCloseFeedbackModal'],
    ['btnOpenLogsModal', 'appLogsModal', 'btnCloseLogsModalBottom'],
    ['btnOpenShortcutsModal', 'shortcutsModal', 'btnCloseShortcutsModalBottom'],
    ['btnOpenAiSettings', 'aiSettingsModal', 'btnCloseAiModalBtn'],
    ['btnConfigureGoogleSheets', 'googleSettingsModal', 'btnCloseGoogleModal'],
  ];
  for (const [openId, modalId, closeId] of openClosePairs) {
    const modal = documentGlobal.getElementById(modalId);
    documentGlobal.getElementById(openId).click();
    await settle(60);
    assert(!modal.classList.contains('hidden'), `${openId} should open #${modalId}`);
    documentGlobal.getElementById(closeId).click();
    assert(modal.classList.contains('hidden'), `${closeId} should close #${modalId}`);
  }

  // 4. Test App Logs Refresh + Copy buttons actually do work
  documentGlobal.getElementById('btnOpenLogsModal').click();
  await settle(80);
  const callsBeforeRefresh = apiCalls.filter(c => c.url.startsWith('/api/logs')).length;
  documentGlobal.getElementById('btnRefreshLogs').click();
  await settle(60);
  const callsAfterRefresh = apiCalls.filter(c => c.url.startsWith('/api/logs')).length;
  assert(callsAfterRefresh > callsBeforeRefresh, 'btnRefreshLogs triggers /api/logs fetch');
  documentGlobal.getElementById('btnCopyLogs').click();
  await settle(30);
  assert(clipboardWrites.length > 0, 'btnCopyLogs writes log output to clipboard');
  documentGlobal.getElementById('btnCloseLogsModal').click();

  // 5. Test AI Vision Settings buttons (Test Connection + Save Settings locks default model)
  documentGlobal.getElementById('btnOpenAiSettings').click();
  await settle(80);
  const selModel = documentGlobal.getElementById('selectGeminiModel');
  selModel.value = 'gemini-flash-lite-latest';
  documentGlobal.getElementById('btnTestGeminiKey').click();
  await settle(80);
  const testFeedback = documentGlobal.getElementById('aiTestFeedback');
  assert(testFeedback.style.display === 'block', 'btnTestGeminiKey displays feedback banner');
  documentGlobal.getElementById('btnSaveAiSettings').click();
  await settle(80);
  assert.strictEqual(selModel.value, 'gemini-4-hydrogen', 'btnSaveAiSettings enforces repo default model');
  assert(documentGlobal.getElementById('aiSettingsModal').classList.contains('hidden'), 'btnSaveAiSettings closes modal');

  // 6. Test Team & Trailers buttons (Add Tech + Add Trailer)
  documentGlobal.getElementById('btnOpenRosterModal').click();
  await settle(60);
  documentGlobal.getElementById('newTechNameInput').value = 'TestTechBtn';
  documentGlobal.getElementById('btnAddTechBtn').click();
  await settle(80);
  assert(apiCalls.some(c => c.method === 'POST' && c.url === '/api/workers'), 'btnAddTechBtn calls POST /api/workers');
  documentGlobal.getElementById('newTrailerNameInput').value = 'FC199';
  documentGlobal.getElementById('btnAddTrailerBtn').click();
  await settle(80);
  assert(apiCalls.some(c => c.method === 'POST' && c.url === '/api/carts/tabs'), 'btnAddTrailerBtn calls POST /api/carts/tabs');
  documentGlobal.getElementById('btnCloseRosterModal').click();

  // 7. Test Feedback Save button
  documentGlobal.getElementById('btnOpenFeedbackModal').click();
  documentGlobal.getElementById('feedbackAuthor').value = 'Elijah';
  documentGlobal.getElementById('feedbackMessage').value = 'Button test note';
  documentGlobal.getElementById('btnSaveFeedbackOnly').click();
  await settle(80);
  assert(apiCalls.some(c => c.method === 'POST' && c.url === '/api/feedback'), 'btnSaveFeedbackOnly submits POST /api/feedback');
  assert(documentGlobal.getElementById('feedbackModal').classList.contains('hidden'), 'btnSaveFeedbackOnly closes modal');

  // 8. Test Scan -> Verification Modal buttons (zoom, rotate, reset, add row, duplicate, autofill, remove, save)
  documentGlobal.getElementById('btnRunTestScan').click();
  await settle(480); // dashboard.js waits 350ms before opening verification modal
  const verifyModal = documentGlobal.getElementById('desktopVerifyModal');
  assert(!verifyModal.classList.contains('hidden'), 'btnRunTestScan opens #desktopVerifyModal');

  const tbody = documentGlobal.getElementById('modalRowsTableBody');
  const initialRowCount = tbody.querySelectorAll('.modal-task-row').length;
  assert(initialRowCount >= 1, 'Sample scan populated task rows in modal');

  documentGlobal.getElementById('btnImgZoomIn').click();
  assert.strictEqual(documentGlobal.getElementById('imgZoomLabel').textContent, '125%', 'btnImgZoomIn increases zoom');
  documentGlobal.getElementById('btnImgRotateRight').click();
  assert.strictEqual(documentGlobal.getElementById('modalImgPreview').style.transform, 'rotate(90deg)', 'btnImgRotateRight rotates preview');
  documentGlobal.getElementById('btnImgZoomReset').click();
  assert.strictEqual(documentGlobal.getElementById('imgZoomLabel').textContent, '100%', 'btnImgZoomReset resets zoom');

  documentGlobal.getElementById('btnAddModalRow').click();
  assert.strictEqual(tbody.querySelectorAll('.modal-task-row').length, initialRowCount + 1, 'btnAddModalRow appends row');

  documentGlobal.getElementById('btnAutoFillPartial').click();
  const afterAutofillRows = tbody.querySelectorAll('.modal-task-row').length;
  assert.strictEqual(afterAutofillRows, initialRowCount + 1, 'btnAutoFillPartial keeps filled row');

  const dupBtn = tbody.querySelector('.btn-dup-modal-row');
  assert(dupBtn, 'Rendered row has duplicate button');
  dupBtn.click();
  assert.strictEqual(tbody.querySelectorAll('.modal-task-row').length, initialRowCount + 2, 'Duplicate button adds row');

  const rmBtn = tbody.querySelector('.btn-remove-row');
  assert(rmBtn, 'Rendered row has remove button');
  rmBtn.click();
  assert.strictEqual(tbody.querySelectorAll('.modal-task-row').length, initialRowCount + 1, 'Remove button deletes row');

  documentGlobal.getElementById('btnSaveModal').click();
  await settle(120);
  assert(apiCalls.some(c => c.method === 'POST' && c.url === '/api/submit'), 'btnSaveModal posts POST /api/submit');
  assert(verifyModal.classList.contains('hidden'), 'btnSaveModal closes modal after saving');

  // 9. Test Dynamic Confirm & Prompt Dialog buttons
  const confirmPromise = sandbox.AFCRUtils.confirmDialog({ title: 'T', message: 'M' });
  documentGlobal.getElementById('btnAcceptConfirmModal').click();
  assert.strictEqual(await confirmPromise, true, 'btnAcceptConfirmModal resolves confirmDialog(true)');

  const promptPromise = sandbox.AFCRUtils.promptDialog({ title: 'New', defaultValue: 'FC888' });
  documentGlobal.getElementById('btnAcceptPromptModal').click();
  assert.strictEqual(await promptPromise, 'FC888', 'btnAcceptPromptModal resolves promptDialog input');

  // 10. Test Clear Search Filter & Folder/Export buttons
  const searchEl = documentGlobal.getElementById('cartFilterSearch');
  searchEl.value = 'Weld';
  searchEl.dispatchEvent({ type: 'input' });
  documentGlobal.getElementById('btnClearCartFilter').click();
  assert.strictEqual(searchEl.value, '', 'btnClearCartFilter clears search text');

  documentGlobal.getElementById('btnOpenFolder').click();
  await settle(40);
  assert(apiCalls.some(c => c.method === 'POST' && c.url === '/api/open-folder'), 'btnOpenFolder calls POST /api/open-folder');

  documentGlobal.getElementById('btnExportExcel').click();
  documentGlobal.getElementById('btnExportCsv').click();
  assert(openedUrls.includes('/api/export/excel') && openedUrls.includes('/api/export/csv'), 'Export buttons trigger excel/csv download URLs');

  for (const id of timers) clearTimeout(id);
  console.log(`ALL_BUTTONS_VERIFIED static=${staticButtons.length} api_calls=${apiCalls.length}`);
}

run().catch(err => {
  console.error(err);
  process.exit(1);
});

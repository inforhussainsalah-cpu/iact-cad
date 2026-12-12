import os
from http.server import BaseHTTPRequestHandler, HTTPServer

HTML = r"""<!DOCTYPE html>
<html lang="dv" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>IACT-CAD ސްޓޫޑިއޯ v1.0</title>
<style>
  :root {
    --bg: #0b0f19;
    --panel: #111827;
    --panel2: #1e293b;
    --border: #334155;
    --accent: #38bdf8;
    --accent2: #22c55e;
    --warn: #f59e0b;
    --danger: #ef4444;
    --text: #f8fafc;
    --muted: #94a3b8;
  }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body {
    margin: 0; background: var(--bg); color: var(--text);
    font-family: system-ui, -apple-system, sans-serif;
    display: flex; flex-direction: column; height: 100vh; overflow: hidden;
  }
  header {
    background: var(--panel); border-bottom: 1px solid var(--border);
    padding: 6px 10px; display: flex; justify-content: space-between;
    align-items: center; gap: 6px; flex-wrap: wrap; z-index: 20;
  }
  .brand { font-weight: 800; font-size: 0.95rem; color: var(--accent); display: flex; align-items: center; gap: 6px; }
  .brand span { font-size: 0.7rem; background: #0284c7; color: #fff; padding: 2px 6px; border-radius: 4px; direction: ltr; }
  .top-actions { display: flex; gap: 5px; flex-wrap: wrap; align-items: center; }
  button, select {
    background: var(--panel2); color: var(--text); border: 1px solid var(--border);
    padding: 5px 9px; border-radius: 6px; font-size: 0.78rem; font-weight: 600;
    cursor: pointer; touch-action: manipulation;
  }
  button.active { background: #0284c7; border-color: var(--accent); color: #fff; box-shadow: 0 0 8px rgba(56,189,248,0.4); }
  button.green { background: #15803d; border-color: var(--accent2); }
  button.danger { background: #991b1b; border-color: var(--danger); }
  .cmd-bar {
    background: #090d16; border-bottom: 1px solid var(--border);
    padding: 5px 10px; display: flex; gap: 6px; align-items: center;
  }
  .cmd-bar span { color: var(--accent); font-weight: 700; font-size: 0.82rem; white-space: nowrap; }
  .cmd-bar input {
    flex: 1; background: var(--panel); color: #fff; border: 1px solid var(--border);
    border-radius: 5px; padding: 5px 8px; font-size: 0.82rem;
  }
  .toolbar {
    background: var(--panel); border-bottom: 1px solid var(--border);
    padding: 5px 8px; display: flex; gap: 5px; overflow-x: auto; white-space: nowrap;
  }
  .main { display: flex; flex: 1; position: relative; overflow: hidden; }
  canvas { flex: 1; display: block; touch-action: none; cursor: crosshair; background: #070b14; }
  .hud-top {
    position: absolute; top: 8px; left: 8px; right: 8px;
    display: flex; justify-content: space-between; pointer-events: none; gap: 6px; flex-wrap: wrap;
  }
  .pill {
    background: rgba(17, 24, 39, 0.88); border: 1px solid var(--border);
    padding: 4px 10px; border-radius: 99px; font-size: 0.75rem; color: var(--muted);
  }
  .pill b { color: var(--accent); direction: ltr; display: inline-block; }
  .zoom-pad {
    position: absolute; bottom: 68px; right: 10px; display: flex; flex-direction: column; gap: 5px; z-index: 15;
  }
  .zoom-pad button { width: 34px; height: 34px; font-size: 1rem; padding: 0; border-radius: 8px; }
  .precision-box {
    position: absolute; bottom: 12px; left: 50%; transform: translateX(-50%);
    background: rgba(15, 23, 42, 0.96); border: 1px solid var(--accent);
    padding: 6px 10px; border-radius: 10px; display: none; gap: 6px;
    align-items: center; z-index: 18; box-shadow: 0 4px 16px rgba(0,0,0,0.6);
  }
  .precision-box.show { display: flex; }
  .precision-box label { font-size: 0.76rem; color: var(--accent); font-weight: 700; white-space: nowrap; }
  .precision-box input {
    width: 68px; background: #090d16; color: #fff; border: 1px solid var(--border);
    border-radius: 5px; padding: 4px 6px; font-size: 0.8rem; direction: ltr;
  }
  .drawer {
    position: absolute; top: 0; bottom: 0; right: 0; width: 255px;
    background: var(--panel); border-left: 1px solid var(--border);
    padding: 10px; z-index: 25; transform: translateX(100%);
    transition: transform 0.2s ease; overflow-y: auto;
  }
  .drawer.open { transform: translateX(0); }
  .layer-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 6px; border: 1px solid var(--border); border-radius: 6px; margin-bottom: 6px;
    font-size: 0.8rem;
  }
  .swatch { width: 12px; height: 12px; border-radius: 50%; display: inline-block; margin-left: 6px; }
  #toast {
    position: absolute; top: 44px; left: 50%; transform: translateX(-50%);
    background: #0284c7; color: #fff; padding: 5px 14px; border-radius: 99px;
    font-size: 0.78rem; font-weight: 700; opacity: 0; transition: opacity 0.2s; pointer-events: none; z-index: 30;
    white-space: nowrap;
  }
</style>
</head>
<body>

<header>
  <div class="brand">📐 IACT-CAD <span>v1.0</span></div>
  <div class="top-actions">
    <button onclick="toggleDrawer()">📚 ފަށަލަތައް</button>
    <button id="btnUnit" onclick="toggleUnit()">މިން: ފޫޓު</button>
    <button id="btnSnap" class="active" onclick="toggleFlag('osnap','btnSnap')">🧲 އޮޓޯ-ގުޅުވުން</button>
    <button id="btnOrtho" onclick="toggleFlag('ortho','btnOrtho')">📐 ސީދާ ރޮނގު</button>
    <button id="btnIact" class="active" onclick="toggleFlag('iact','btnIact')">🧠 IACT ވިސްނުން</button>
    <button onclick="undo()">↩️ ފަހަތަށް</button>
    <button class="green" onclick="exportDXF()">⬇️ DXF ފައިލް</button>
    <button onclick="exportSVG()">⬇️ ފޮޓޯ (SVG)</button>
  </div>
</header>

<div class="cmd-bar">
  <span>އަމުރު&gt;</span>
  <input id="cmdInput" type="text" placeholder="މިސާލު: ހަތަރެސްކަން 45 45، ވަށްބުރު 14، ރޮނގު 10" onkeydown="handleCmd(event)">
  <button class="green" onclick="runCmdText()">ކުރަހާ</button>
</div>

<div class="toolbar" id="toolbar">
  <button id="t_select" onclick="setTool('select')">👆 ހޮވާ</button>
  <button id="t_pan" onclick="setTool('pan')">✋ ޞަފްޙާ ޖައްސާ</button>
  <button id="t_line" class="active" onclick="setTool('line')">📏 ރޮނގު</button>
  <button id="t_pline" onclick="setTool('pline')">〰️ ގުޅޭ ރޮނގު</button>
  <button id="t_rect" onclick="setTool('rect')">⬜ ހަތަރެސްކަން</button>
  <button id="t_circle" onclick="setTool('circle')">⭕ ވަށްބުރު</button>
  <button id="t_arc" onclick="setTool('arc')">🌙 ދުނި</button>
  <button id="t_dim" onclick="setTool('dim')">📐 މިންޖަހާ</button>
  <button id="t_text" onclick="setTool('text')">🔤 ލިޔުން</button>
  <button id="t_move" onclick="setTool('move')">✥ ތަން ބަދަލު</button>
  <button id="t_copy" onclick="setTool('copy')">📋 ކޮޕީ</button>
  <button onclick="offsetSelected()">🔲 ފާރު ބޯމިން</button>
  <button class="danger" onclick="deleteSelected()">🗑️ ފޮހެލާ</button>
</div>

<div class="main">
  <div id="toast"></div>
  <div class="hud-top">
    <div class="pill" id="coordHud">X: <b>0.00</b> | Y: <b>0.00</b> ފޫޓު</div>
    <div class="pill" id="liveHud">ކުރަހަން ތައްޔާރު</div>
  </div>

  <div class="drawer" id="drawer">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <b>ފަށަލަތައް (Layers)</b>
      <button onclick="toggleDrawer()">✕</button>
    </div>
    <div id="layerList"></div>
    <hr style="border-color:var(--border);margin:12px 0;">
    <div style="display:flex;flex-direction:column;gap:6px;">
      <button onclick="saveJSON()">💾 ޕްރޮޖެކްޓް ސޭވްކުރޭ (.JSON)</button>
      <button onclick="document.getElementById('fileLoad').click()">📂 ޕްރޮޖެކްޓް ހުޅުވާ (.JSON)</button>
      <input id="fileLoad" type="file" accept=".json" style="display:none" onchange="loadJSON(event)">
      <button class="danger" onclick="clearAll()">🧹 މުޅި ޞަފްޙާ ސާފުކުރޭ</button>
    </div>
  </div>

  <canvas id="cad"></canvas>

  <div class="zoom-pad">
    <button onclick="zoomBy(1.25)">+</button>
    <button onclick="zoomBy(0.8)">−</button>
    <button onclick="zoomFit()" title="މުޅި ކުރެހުން ދައްކާ">⛶</button>
  </div>

  <div class="precision-box" id="precBox">
    <label id="precLabel">ދިގުމިން:</label>
    <input id="precVal" type="number" step="any" placeholder="14">
    <label>އޭންގަލް (°):</label>
    <input id="precAng" type="number" step="any" placeholder="0">
    <button class="green" onclick="applyPrecision()">ރަނގަޅު</button>
    <button onclick="cancelDraft()">✕</button>
  </div>
</div>

<script>
const canvas = document.getElementById('cad');
const ctx = canvas.getContext('2d');

let state = {
  tool: 'line',
  unit: 'ft',
  osnap: true,
  ortho: false,
  iact: true,
  activeLayer: 'WALLS',
  layers: {
    WALLS:      { name: 'ފާރުތައް', color: '#38bdf8', visible: true },
    STRUCTURAL: { name: 'ތަނބާއި ބީމް', color: '#f59e0b', visible: true },
    ELECTRICAL: { name: 'ކަރަންޓު ވައިރިންގ', color: '#ef4444', visible: true },
    DIMENSIONS: { name: 'މިންތައް', color: '#22c55e', visible: true },
    FURNITURE:  { name: 'ފަރުނީޗަރާއި އެހެނިހެން', color: '#c084fc', visible: true }
  },
  entities: [],
  selectedId: null
};

let undoStack = [];
let cam = { x: 0, y: 0, scale: 10 };
let draft = [];
let cursorWorld = { x: 0, y: 0 };
let activeSnap = null;
let iactGuides = [];
let isPanning = false;
let panStart = { x: 0, y: 0 };
let pinchDist = 0;

function unitDv() {
  return state.unit === 'ft' ? 'ފޫޓު' : 'މީޓަރު';
}

function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.style.opacity = '1';
  clearTimeout(el._t);
  el._t = setTimeout(() => el.style.opacity = '0', 2400);
}

function saveLocal() {
  try { localStorage.setItem('iact_cad_v1', JSON.stringify(state)); } catch (e) {}
}

function loadLocal() {
  try {
    const raw = localStorage.getItem('iact_cad_v1');
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && Array.isArray(parsed.entities)) {
        state.entities = parsed.entities;
        state.unit = parsed.unit || 'ft';
        state.osnap = parsed.osnap !== undefined ? parsed.osnap : true;
        state.ortho = !!parsed.ortho;
        state.iact = parsed.iact !== undefined ? parsed.iact : true;
      }
    }
  } catch (e) {}
  document.getElementById('btnUnit').textContent = 'މިން: ' + unitDv();
}

function pushUndo() {
  undoStack.push(JSON.stringify(state.entities));
  if (undoStack.length > 40) undoStack.shift();
  saveLocal();
}

function undo() {
  if (draft.length > 0) { cancelDraft(); return; }
  if (!undoStack.length) { toast('ފަހަތަށް ޖައްސާނެ ކަމެއް ނެތް'); return; }
  state.entities = JSON.parse(undoStack.pop());
  state.selectedId = null;
  saveLocal();
  render();
  toast('ފަހަތަށް ޖައްސައިފި');
}

function resize() {
  canvas.width = canvas.parentElement.clientWidth;
  canvas.height = canvas.parentElement.clientHeight;
  render();
}
window.addEventListener('resize', resize);

function w2s(wx, wy) {
  return {
    x: canvas.width / 2 + (wx - cam.x) * cam.scale,
    y: canvas.height / 2 - (wy - cam.y) * cam.scale
  };
}

function s2w(sx, sy) {
  return {
    x: cam.x + (sx - canvas.width / 2) / cam.scale,
    y: cam.y - (sy - canvas.height / 2) / cam.scale
  };
}

function setTool(t) {
  state.tool = t;
  draft = [];
  updatePrecisionUI();
  document.querySelectorAll('#toolbar button').forEach(b => b.classList.remove('active'));
  const btn = document.getElementById('t_' + t);
  if (btn) btn.classList.add('active');
  canvas.style.cursor = (t === 'pan') ? 'grab' : (t === 'select' ? 'default' : 'crosshair');
  render();
}

function toggleFlag(key, btnId) {
  state[key] = !state[key];
  document.getElementById(btnId).classList.toggle('active', state[key]);
  render();
}

function toggleUnit() {
  state.unit = state.unit === 'ft' ? 'm' : 'ft';
  document.getElementById('btnUnit').textContent = 'މިން: ' + unitDv();
  render();
}

function toggleDrawer() {
  document.getElementById('drawer').classList.toggle('open');
  renderLayers();
}

function renderLayers() {
  const box = document.getElementById('layerList');
  box.innerHTML = '';
  Object.entries(state.layers).forEach(([k, l]) => {
    const row = document.createElement('div');
    row.className = 'layer-row';
    row.style.borderColor = state.activeLayer === k ? 'var(--accent)' : 'var(--border)';
    row.innerHTML = `
      <div onclick="state.activeLayer='${k}';renderLayers()" style="cursor:pointer;flex:1;">
        <span class="swatch" style="background:${l.color}"></span>
        <b>${l.name}</b>
      </div>
      <button onclick="state.layers['${k}'].visible=!state.layers['${k}'].visible;renderLayers();render()">
        ${l.visible ? '👁️' : '🚫'}
      </button>
    `;
    box.appendChild(row);
  });
}

function getAllVertices() {
  const pts = [];
  state.entities.forEach(e => {
    if (!state.layers[e.layer]?.visible) return;
    if (e.type === 'line' || e.type === 'dim') {
      pts.push({ x: e.x1, y: e.y1 });
      pts.push({ x: e.x2, y: e.y2 });
      pts.push({ x: (e.x1 + e.x2) / 2, y: (e.y1 + e.y2) / 2 });
    } else if (e.type === 'rect') {
      const c = [
        { x: e.x1, y: e.y1 }, { x: e.x2, y: e.y1 },
        { x: e.x2, y: e.y2 }, { x: e.x1, y: e.y2 }
      ];
      c.forEach((p, i) => {
        pts.push(p);
        const n = c[(i + 1) % 4];
        pts.push({ x: (p.x + n.x) / 2, y: (p.y + n.y) / 2 });
      });
    } else if (e.type === 'circle' || e.type === 'arc') {
      pts.push({ x: e.cx, y: e.cy });
      pts.push({ x: e.cx + e.r, y: e.cy });
      pts.push({ x: e.cx - e.r, y: e.cy });
      pts.push({ x: e.cx, y: e.cy + e.r });
      pts.push({ x: e.cx, y: e.cy - e.r });
    } else if (e.type === 'pline') {
      e.pts.forEach((p, i) => {
        pts.push({ x: p.x, y: p.y });
        if (i > 0) {
          const prev = e.pts[i - 1];
          pts.push({ x: (p.x + prev.x) / 2, y: (p.y + prev.y) / 2 });
        }
      });
    }
  });
  return pts;
}

function computeSnap(raw) {
  let pt = { x: raw.x, y: raw.y };
  activeSnap = null;
  iactGuides = [];

  if (state.ortho && draft.length > 0) {
    const base = draft[draft.length - 1];
    const dx = Math.abs(pt.x - base.x);
    const dy = Math.abs(pt.y - base.y);
    if (dx >= dy) pt.y = base.y;
    else pt.x = base.x;
  }

  const tol = 18 / cam.scale;
  const verts = getAllVertices();

  if (state.osnap) {
    let bestD = tol;
    verts.forEach(v => {
      const d = Math.hypot(pt.x - v.x, pt.y - v.y);
      if (d < bestD) {
        bestD = d;
        pt = { x: v.x, y: v.y };
        activeSnap = v;
      }
    });
  }

  if (!activeSnap && state.iact) {
    const gTol = 10 / cam.scale;
    verts.forEach(v => {
      if (Math.abs(pt.x - v.x) < gTol) {
        pt.x = v.x;
        iactGuides.push({ x1: v.x, y1: v.y, x2: pt.x, y2: pt.y });
      }
      if (Math.abs(pt.y - v.y) < gTol) {
        pt.y = v.y;
        iactGuides.push({ x1: v.x, y1: v.y, x2: pt.x, y2: pt.y });
      }
    });
  }

  if (!activeSnap && !iactGuides.length) {
    const step = cam.scale > 25 ? 0.5 : (cam.scale < 4 ? 5 : 1);
    pt.x = Math.round(pt.x / step) * step;
    pt.y = Math.round(pt.y / step) * step;
  }
  return pt;
}

function updatePrecisionUI() {
  const box = document.getElementById('precBox');
  const lbl = document.getElementById('precLabel');
  if (draft.length > 0 && ['line', 'pline', 'rect', 'circle', 'dim'].includes(state.tool)) {
    box.classList.add('show');
    lbl.textContent = (state.tool === 'circle' ? 'ރޭޑިއަސް' : 'ދިގުމިން') + ` (${unitDv()}):`;
  } else {
    box.classList.remove('show');
  }
}

function applyPrecision() {
  if (!draft.length) return;
  const len = parseFloat(document.getElementById('precVal').value);
  const ang = parseFloat(document.getElementById('precAng').value || '0') * Math.PI / 180;
  if (isNaN(len) || len <= 0) { toast('ރަނގަޅު މިންވަރެއް ޖައްސަވާ'); return; }
  const p0 = draft[draft.length - 1];
  const p1 = { x: p0.x + len * Math.cos(ang), y: p0.y + len * Math.sin(ang) };
  commitPoint(p1);
  document.getElementById('precVal').value = '';
}

function cancelDraft() {
  if (state.tool === 'pline' && draft.length >= 2) {
    pushUndo();
    state.entities.push({ id: Date.now(), type: 'pline', layer: state.activeLayer, pts: [...draft] });
    saveLocal();
  }
  draft = [];
  updatePrecisionUI();
  render();
}

function commitPoint(pt) {
  const t = state.tool;
  if (t === 'select') {
    selectAt(pt);
    return;
  }
  if (t === 'text') {
    const txt = prompt('ކުރެހުމުގައި ޖަހާނެ ލިޔުން ލިޔުއްވާ:');
    if (txt) {
      pushUndo();
      state.entities.push({ id: Date.now(), type: 'text', layer: state.activeLayer, x: pt.x, y: pt.y, text: txt });
      saveLocal();
      render();
    }
    return;
  }
  if (t === 'move' || t === 'copy') {
    if (!state.selectedId) { toast('ފުރަތަމަ "ހޮވާ" ބަޓަންއިން އެއްޗެއް ހޮއްވަވާ'); return; }
    if (draft.length === 0) {
      draft.push(pt);
      toast('ދެން ގެންދަން ބޭނުންވާ ތަނަށް ފިތާލައްވާ');
    } else {
      const dx = pt.x - draft[0].x, dy = pt.y - draft[0].y;
      pushUndo();
      const idx = state.entities.findIndex(e => e.id === state.selectedId);
      if (idx >= 0) {
        const clone = JSON.parse(JSON.stringify(state.entities[idx]));
        shiftEntity(clone, dx, dy);
        if (t === 'move') state.entities[idx] = clone;
        else { clone.id = Date.now(); state.entities.push(clone); }
      }
      draft = [];
      saveLocal();
      render();
      toast(t === 'move' ? 'ތަން ބަދަލުކުރެވިއްޖެ' : 'ކޮޕީކުރެވިއްޖެ');
    }
    return;
  }

  if (t === 'line' || t === 'rect' || t === 'circle' || t === 'dim') {
    if (draft.length === 0) {
      draft.push(pt);
      updatePrecisionUI();
    } else {
      const p0 = draft[0];
      pushUndo();
      if (t === 'line' || t === 'dim') {
        state.entities.push({ id: Date.now(), type: t, layer: t === 'dim' ? 'DIMENSIONS' : state.activeLayer, x1: p0.x, y1: p0.y, x2: pt.x, y2: pt.y });
      } else if (t === 'rect') {
        state.entities.push({ id: Date.now(), type: 'rect', layer: state.activeLayer, x1: p0.x, y1: p0.y, x2: pt.x, y2: pt.y });
      } else if (t === 'circle') {
        const r = Math.hypot(pt.x - p0.x, pt.y - p0.y);
        if (r > 0) state.entities.push({ id: Date.now(), type: 'circle', layer: state.activeLayer, cx: p0.x, cy: p0.y, r });
      }
      draft = [];
      updatePrecisionUI();
      saveLocal();
    }
  } else if (t === 'pline') {
    if (draft.length >= 3 && Math.hypot(pt.x - draft[0].x, pt.y - draft[0].y) < (14 / cam.scale)) {
      draft.push({ ...draft[0] });
      cancelDraft();
      return;
    }
    draft.push(pt);
    updatePrecisionUI();
  } else if (t === 'arc') {
    draft.push(pt);
    if (draft.length === 3) {
      const [c, p1, p2] = draft;
      const r = Math.hypot(p1.x - c.x, p1.y - c.y);
      const a1 = Math.atan2(p1.y - c.y, p1.x - c.x);
      const a2 = Math.atan2(p2.y - c.y, p2.x - c.x);
      if (r > 0) {
        pushUndo();
        state.entities.push({ id: Date.now(), type: 'arc', layer: state.activeLayer, cx: c.x, cy: c.y, r, a1, a2 });
        saveLocal();
      }
      draft = [];
    }
  }
  render();
}

function shiftEntity(e, dx, dy) {
  if (e.type === 'line' || e.type === 'rect' || e.type === 'dim') {
    e.x1 += dx; e.y1 += dy; e.x2 += dx; e.y2 += dy;
  } else if (e.type === 'circle' || e.type === 'arc') {
    e.cx += dx; e.cy += dy;
  } else if (e.type === 'text') {
    e.x += dx; e.y += dy;
  } else if (e.type === 'pline') {
    e.pts.forEach(p => { p.x += dx; p.y += dy; });
  }
}

function selectAt(pt) {
  const tol = 16 / cam.scale;
  let found = null;
  for (let i = state.entities.length - 1; i >= 0; i--) {
    const e = state.entities[i];
    if (!state.layers[e.layer]?.visible) continue;
    if (e.type === 'line' || e.type === 'dim') {
      if (distToSeg(pt, { x: e.x1, y: e.y1 }, { x: e.x2, y: e.y2 }) < tol) { found = e.id; break; }
    } else if (e.type === 'rect') {
      const c = [{ x: e.x1, y: e.y1 }, { x: e.x2, y: e.y1 }, { x: e.x2, y: e.y

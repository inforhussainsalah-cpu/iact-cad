import os
from http.server import BaseHTTPRequestHandler, HTTPServer

HTML = r"""<!DOCTYPE html>
<html lang="dv" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>IACT-CAD ސްޓޫޑިއޯ v2.0 (2D / 3D / BOQ / 4D)</title>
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
    --purple: #c084fc;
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
  button.warn { background: #b45309; border-color: var(--warn); }
  button.purple { background: #6b21a8; border-color: var(--purple); }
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
  #view3d {
    position: absolute; inset: 0; display: none; flex-direction: column;
    background: #070b14; z-index: 19;
  }
  #view3d.active { display: flex; }
  #canvas3d { width: 100%; height: 100%; display: block; touch-action: none; cursor: grab; }
  .panel3d-top {
    position: absolute; top: 10px; left: 10px; right: 10px;
    display: flex; justify-content: space-between; align-items: center;
    gap: 8px; flex-wrap: wrap; pointer-events: none; z-index: 21;
  }
  .panel3d-top > * { pointer-events: auto; }
  .panel4d-bar {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    width: min(94%, 560px); background: rgba(15, 23, 42, 0.96);
    border: 1px solid var(--purple); border-radius: 12px; padding: 10px 14px;
    z-index: 22; box-shadow: 0 8px 24px rgba(0,0,0,0.65);
  }
  .stage-btns { display: flex; gap: 5px; flex-wrap: wrap; margin-top: 8px; }
  .stage-btns button { flex: 1; min-width: 72px; font-size: 0.72rem; padding: 5px 6px; }
  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(0,0,0,0.72);
    display: none; justify-content: center; align-items: center; z-index: 40; padding: 14px;
  }
  .modal-backdrop.open { display: flex; }
  .modal-card {
    width: min(96%, 540px); max-height: 85vh; overflow-y: auto;
    background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 14px;
  }
  .boq-table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 0.82rem; }
  .boq-table th, .boq-table td { border: 1px solid var(--border); padding: 7px 8px; text-align: right; }
  .boq-table th { background: var(--panel2); color: var(--accent); }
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
    position: fixed; top: 54px; left: 50%; transform: translateX(-50%);
    background: #0284c7; color: #fff; padding: 5px 14px; border-radius: 99px;
    font-size: 0.78rem; font-weight: 700; opacity: 0; transition: opacity 0.2s; pointer-events: none; z-index: 50;
    white-space: nowrap;
  }
</style>
</head>
<body>

<header>
  <div class="brand">📐 IACT-CAD <span>v2.0</span></div>
  <div class="top-actions">
    <button id="btn3dToggle" class="active" onclick="open3DView(false)">🧊 3D ބަލާ</button>
    <button class="purple" onclick="open3DView(true)">⏳ 4D ތަރުތީބު</button>
    <button class="warn" onclick="openBOQ()">📊 ތަކެތީގެ ހިސާބު</button>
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

  <div id="view3d">
    <div class="panel3d-top">
      <div class="pill" id="info3d">3D / 4D އިމާރާތް — އިނގިލިން އަނބުރާ ބައްލަވާ</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
        <span class="pill" style="padding:3px 8px;">
          ފާރު އުސްމިން:
          <input id="wallHeightInp" type="number" min="3" max="40" step="0.5" value="10"
            style="width:54px;background:#090d16;color:#fff;border:1px solid var(--border);border-radius:4px;padding:2px 4px;direction:ltr;"
            onchange="render3D()">
        </span>
        <button class="warn" onclick="openBOQ()">📊 ތަކެތީގެ ހިސާބު</button>
        <button class="danger" onclick="close3DView()">✕ 2D ކުރެހުމަށް</button>
      </div>
    </div>

    <canvas id="canvas3d"></canvas>

    <div class="panel4d-bar" id="panel4d">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <b style="color:var(--purple);font-size:0.86rem;">⏳ 4D މަސައްކަތުގެ ތަރުތީބު</b>
        <span id="stageLabel4d" style="font-size:0.8rem;color:var(--accent2);font-weight:700;">100% — ފުރިހަމަ 3D</span>
      </div>
      <input id="slider4d" type="range" min="0" max="100" value="100"
        style="width:100%;margin-top:8px;accent-color:var(--purple);"
        oninput="setProgress4D(this.value)">
      <div class="stage-btns">
        <button onclick="setProgress4D(0)">0% ހުސްބިން</button>
        <button onclick="setProgress4D(25)">25% ބިންގާ</button>
        <button onclick="setProgress4D(50)">50% ތަނބު</button>
        <button onclick="setProgress4D(80)">80% ފާރުތައް</button>
        <button class="green" onclick="setProgress4D(100)">100% ފުރިހަމަ</button>
      </div>
    </div>
  </div>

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

<div class="modal-backdrop" id="boqModal">
  <div class="modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <b style="color:var(--warn);font-size:0.95rem;">📊 ތަކެތީގެ ލަފާކުރެވޭ ހިސާބު (BOQ)</b>
      <button onclick="closeBOQ()">✕</button>
    </div>
    <p style="color:var(--muted);font-size:0.78rem;margin:6px 0 0;">
      ކުރަހާފައިވާ ރޮނގުތަކާއި، ހަތަރެސްކަންތަކާއި، ވަށްބުރުތަކުގެ ދިގުމިނަށާއި ފާރުގެ އުސްމިނަށް ބަލައި ތައްޔާރުކޮށްފައިވާ ލަފާކުރެވޭ ހިސާބެވެ.
    </p>
    <div id="boqContent"></div>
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

let view3dState = {
  open: false,
  yaw: 0.65,
  pitch: 0.48,
  dist: 75,
  progress4d: 100,
  dragging: false,
  lastX: 0,
  lastY: 0
};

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
  try { localStorage.setItem('iact_cad_v2', JSON.stringify(state)); } catch (e) {}
}

function loadLocal() {
  try {
    const raw = localStorage.getItem('iact_cad_v2') || localStorage.getItem('iact_cad_v1');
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
  const c3 = document.getElementById('canvas3d');
  if (c3 && view3dState.open) {
    c3.width = c3.parentElement.clientWidth;
    c3.height = c3.parentElement.clientHeight;
    render3D();
  }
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
      const c = [{ x: e.x1, y: e.y1 }, { x: e.x2, y: e.y1 }, { x: e.x2, y: e.y2 }, { x: e.x1, y: e.y2 }];
      for (let j = 0; j < 4; j++) {
        if (distToSeg(pt, c[j], c[(j + 1) % 4]) < tol) { found = e.id; break; }
      }
      if (found) break;
    } else if (e.type === 'circle' || e.type === 'arc') {
      const d = Math.abs(Math.hypot(pt.x - e.cx, pt.y - e.cy) - e.r);
      if (d < tol || Math.hypot(pt.x - e.cx, pt.y - e.cy) < tol) { found = e.id; break; }
    } else if (e.type === 'pline') {
      for (let j = 1; j < e.pts.length; j++) {
        if (distToSeg(pt, e.pts[j - 1], e.pts[j]) < tol) { found = e.id; break; }
      }
      if (found) break;
    } else if (e.type === 'text') {
      if (Math.hypot(pt.x - e.x, pt.y - e.y) < tol * 1.5) { found = e.id; break; }
    }
  }
  state.selectedId = found;
  toast(found ? 'ހޮވިއްޖެ — ތަން ބަދަލުކުރުން، ކޮޕީ، ފާރު ބޯމިން ނުވަތަ ފޮހެލުން ބޭނުންކުރެވޭނެ' : 'އެއްވެސް އެއްޗެއް ނުހޮވޭ');
  render();
}

function distToSeg(p, a, b) {
  const l2 = (b.x - a.x) ** 2 + (b.y - a.y) ** 2;
  if (l2 === 0) return Math.hypot(p.x - a.x, p.y - a.y);
  let t = ((p.x - a.x) * (b.x - a.x) + (p.y - a.y) * (b.y - a.y)) / l2;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(p.x - (a.x + t * (b.x - a.x)), p.y - (a.y + t * (b.y - a.y)));
}

function offsetSelected() {
  if (!state.selectedId) { toast('ފުރަތަމަ "ހޮވާ" ބަޓަންއިން އެއްޗެއް ހޮއްވަވާ'); return; }
  const d = parseFloat(prompt(`ފާރުގެ ބޯމިން ނުވަތަ ދުރުމިން ޖައްސަވާ (${unitDv()}):`, '0.5'));
  if (isNaN(d) || d === 0) return;
  const e = state.entities.find(x => x.id === state.selectedId);
  if (!e) return;
  pushUndo();
  const c = JSON.parse(JSON.stringify(e));
  c.id = Date.now();
  if (c.type === 'circle' || c.type === 'arc') c.r = Math.max(0.1, c.r + d);
  else if (c.type === 'rect') {
    const minX = Math.min(c.x1, c.x2) - d, maxX = Math.max(c.x1, c.x2) + d;
    const minY = Math.min(c.y1, c.y2) - d, maxY = Math.max(c.y1, c.y2) + d;
    c.x1 = minX; c.y1 = minY; c.x2 = maxX; c.y2 = maxY;
  } else if (c.type === 'line') {
    const ang = Math.atan2(c.y2 - c.y1, c.x2 - c.x1) + Math.PI / 2;
    c.x1 += d * Math.cos(ang); c.y1 += d * Math.sin(ang);
    c.x2 += d * Math.cos(ang); c.y2 += d * Math.sin(ang);
  }
  state.entities.push(c);
  saveLocal();
  render();
  toast('ފާރު ބޯމިން އެޅިއްޖެ');
}

function deleteSelected() {
  if (!state.selectedId) { toast('ފޮހެލަން އެއްޗެއް ހޮއްވަވާ'); return; }
  pushUndo();
  state.entities = state.entities.filter(e => e.id !== state.selectedId);
  state.selectedId = null;
  saveLocal();
  render();
  toast('ފޮހެލެވިއްޖެ');
}

function clearAll() {
  if (!confirm('ހުރިހާ ކުރެހުމެއް ފޮހެލަންވީތޯ؟')) return;
  pushUndo();
  state.entities = [];
  state.selectedId = null;
  draft = [];
  saveLocal();
  render();
  toast('މުޅި ޞަފްޙާ ސާފުކުރެވިއްޖެ');
}

function handleCmd(ev) {
  if (ev.key === 'Enter') runCmdText();
}

function runCmdText() {
  const inp = document.getElementById('cmdInput');
  const raw = inp.value.trim().toLowerCase();
  if (!raw) return;
  inp.value = '';
  const parts = raw.split(/[\s,x×]+/);
  const cmd = parts[0];

  if (cmd === 'l' || cmd === 'line' || cmd === 'ރޮނގު') {
    if (parts[1]) {
      const len = parseFloat(parts[1]);
      if (!isNaN(len)) {
        pushUndo();
        state.entities.push({ id: Date.now(), type: 'line', layer: state.activeLayer, x1: 0, y1: 0, x2: len, y2: 0 });
        saveLocal(); zoomFit(); toast(`${len} ${unitDv()} ގެ ރޮނގެއް ކުރެހިއްޖެ`); return;
      }
    }
    setTool('line');
  } else if (cmd === 'pl' || cmd === 'pline' || cmd === 'ގުޅޭ') setTool('pline');
  else if (cmd === 'rec' || cmd === 'rect' || cmd === 'ހަތަރެސްކަން') {
    if (parts[1] && parts[2]) {
      const w = parseFloat(parts[1]), h = parseFloat(parts[2]);
      if (!isNaN(w) && !isNaN(h)) {
        pushUndo();
        state.entities.push({ id: Date.now(), type: 'rect', layer: state.activeLayer, x1: -w / 2, y1: -h / 2, x2: w / 2, y2: h / 2 });
        saveLocal(); zoomFit(); toast(`${w}×${h} ${unitDv()} ގެ ހަތަރެސްކަނެއް ކުރެހިއްޖެ`); return;
      }
    }
    setTool('rect');
  } else if (cmd === 'c' || cmd === 'circle' || cmd === 'ވަށްބުރު') {
    if (parts[1]) {
      const dia = parseFloat(parts[1]);
      if (!isNaN(dia)) {
        pushUndo();
        state.entities.push({ id: Date.now(), type: 'circle', layer: state.activeLayer, cx: 0, cy: 0, r: dia / 2 });
        saveLocal(); zoomFit(); toast(`${dia} ${unitDv()} ގެ ވަށްބުރެއް ކުރެހިއްޖެ`); return;
      }
    }
    setTool('circle');
  } else if (cmd === 'a' || cmd === 'arc' || cmd === 'ދުނި') setTool('arc');
  else if (cmd === 'dim' || cmd === 'މިން') setTool('dim');
  else if (cmd === 'm' || cmd === 'move' || cmd === 'ތަން') setTool('move');
  else if (cmd === 'co' || cmd === 'copy' || cmd === 'ކޮޕީ') setTool('copy');
  else if (cmd === 'o' || cmd === 'offset' || cmd === 'ބޯމިން') offsetSelected();
  else if (cmd === 'z' || cmd === 'undo' || cmd === 'ފަހަތަށް') undo();
  else toast('މިސާލު: ހަތަރެސްކަން 45 45 ނުވަތަ ވަށްބުރު 14');
}

function zoomBy(f) {
  cam.scale = Math.max(1, Math.min(200, cam.scale * f));
  render();
}

function zoomFit() {
  if (!state.entities.length) { cam = { x: 0, y: 0, scale: 10 }; render(); return; }
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  getAllVertices().forEach(v => {
    minX = Math.min(minX, v.x); minY = Math.min(minY, v.y);
    maxX = Math.max(maxX, v.x); maxY = Math.max(maxY, v.y);
  });
  if (!isFinite(minX)) return;
  cam.x = (minX + maxX) / 2;
  cam.y = (minY + maxY) / 2;
  const span = Math.max(maxX - minX, maxY - minY, 5);
  cam.scale = Math.min(canvas.width, canvas.height) / (span * 1.4);
  render();
}

function getPos(ev) {
  const r = canvas.getBoundingClientRect();
  return { x: ev.clientX - r.left, y: ev.clientY - r.top };
}

canvas.addEventListener('wheel', ev => {
  ev.preventDefault();
  zoomBy(ev.deltaY < 0 ? 1.15 : 0.87);
}, { passive: false });

canvas.addEventListener('pointerdown', ev => {
  const p = getPos(ev);
  if (state.tool === 'pan' || ev.button === 1) {
    isPanning = true;
    panStart = { x: p.x, y: p.y, cx: cam.x, cy: cam.y };
    return;
  }
  const snapped = computeSnap(s2w(p.x, p.y));
  cursorWorld = snapped;
  commitPoint(snapped);
});

canvas.addEventListener('pointermove', ev => {
  const p = getPos(ev);
  if (isPanning) {
    cam.x = panStart.cx - (p.x - panStart.x) / cam.scale;
    cam.y = panStart.cy + (p.y - panStart.y) / cam.scale;
    render();
    return;
  }
  cursorWorld = computeSnap(s2w(p.x, p.y));
  document.getElementById('coordHud').innerHTML = `X: <b>${cursorWorld.x.toFixed(2)}</b> | Y: <b>${cursorWorld.y.toFixed(2)}</b> ${unitDv()}`;
  if (draft.length > 0) {
    const p0 = draft[draft.length - 1];
    const d = Math.hypot(cursorWorld.x - p0.x, cursorWorld.y - p0.y);
    const a = (Math.atan2(cursorWorld.y - p0.y, cursorWorld.x - p0.x) * 180 / Math.PI + 360) % 360;
    document.getElementById('liveHud').innerHTML = `ދިގުމިން: <b>${d.toFixed(2)}</b> ${unitDv()} | އޭންގަލް: <b>${a.toFixed(1)}°</b>`;
  }
  render();
});

canvas.addEventListener('pointerup', () => { isPanning = false; });

canvas.addEventListener('touchstart', ev => {
  if (ev.touches.length === 2) {
    isPanning = true;
    const t0 = ev.touches[0], t1 = ev.touches[1];
    pinchDist = Math.hypot(t1.clientX - t0.clientX, t1.clientY - t0.clientY);
    panStart = { x: (t0.clientX + t1.clientX) / 2, y: (t0.clientY + t1.clientY) / 2, cx: cam.x, cy: cam.y, scale: cam.scale };
  }
}, { passive: true });

canvas.addEventListener('touchmove', ev => {
  if (ev.touches.length === 2 && isPanning) {
    const t0 = ev.touches[0], t1 = ev.touches[1];
    const nd = Math.hypot(t1.clientX - t0.clientX, t1.clientY - t0.clientY);
    const mx = (t0.clientX + t1.clientX) / 2, my = (t0.clientY + t1.clientY) / 2;
    cam.scale = Math.max(1, Math.min(200, panStart.scale * (nd / pinchDist)));
    cam.x = panStart.cx - (mx - panStart.x) / cam.scale;
    cam.y = panStart.cy + (my - panStart.y) / cam.scale;
    render();
  }
}, { passive: true });

function drawGrid() {
  const step = cam.scale > 25 ? 1 : (cam.scale < 4 ? 10 : 5);
  const tl = s2w(0, 0), br = s2w(canvas.width, canvas.height);
  const x0 = Math.floor(tl.x / step) * step;
  const y0 = Math.floor(br.y / step) * step;

  ctx.lineWidth = 1;
  for (let x = x0; x <= br.x; x += step) {
    const sx = w2s(x, 0).x;
    ctx.strokeStyle = Math.abs(x) < 1e-6 ? '#1d4ed8' : (x % (step * 5) === 0 ? '#1e293b' : '#0f172a');
    ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx, canvas.height); ctx.stroke();
  }
  for (let y = y0; y <= tl.y; y += step) {
    const sy = w2s(0, y).y;
    ctx.strokeStyle = Math.abs(y) < 1e-6 ? '#b91c1c' : (y % (step * 5) === 0 ? '#1e293b' : '#0f172a');
    ctx.beginPath(); ctx.moveTo(0, sy); ctx.lineTo(canvas.width, sy); ctx.stroke();
  }
}

function drawEntity(e, isPreview = false) {
  const col = isPreview ? '#38bdf8' : (e.id === state.selectedId ? '#22c55e' : (state.layers[e.layer]?.color || '#fff'));
  ctx.strokeStyle = col;
  ctx.fillStyle = col;
  ctx.lineWidth = (e.id === state.selectedId) ? 2.6 : 1.8;
  ctx.setLineDash(isPreview ? [5, 5] : []);

  if (e.type === 'line' || e.type === 'dim') {
    const a = w2s(e.x1, e.y1), b = w2s(e.x2, e.y2);
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    if (e.type === 'dim') {
      const dist = Math.hypot(e.x2 - e.x1, e.y2 - e.y1).toFixed(2) + ' ' + unitDv();
      ctx.font = 'bold 12px sans-serif';
      ctx.fillText(dist, (a.x + b.x) / 2 + 4, (a.y + b.y) / 2 - 6);
    }
  } else if (e.type === 'rect') {
    const a = w2s(e.x1, e.y1), b = w2s(e.x2, e.y2);
    ctx.strokeRect(Math.min(a.x, b.x), Math.min(a.y, b.y), Math.abs(b.x - a.x), Math.abs(b.y - a.y));
  } else if (e.type === 'circle') {
    const c = w2s(e.cx, e.cy);
    ctx.beginPath(); ctx.arc(c.x, c.y, e.r * cam.scale, 0, Math.PI * 2); ctx.stroke();
  } else if (e.type === 'arc') {
    const c = w2s(e.cx, e.cy);
    ctx.beginPath(); ctx.arc(c.x, c.y, e.r * cam.scale, -e.a1, -e.a2, true); ctx.stroke();
  } else if (e.type === 'pline') {
    if (e.pts.length < 2) return;
    ctx.beginPath();
    e.pts.forEach((p, i) => {
      const s = w2s(p.x, p.y);
      if (i === 0) ctx.moveTo(s.x, s.y); else ctx.lineTo(s.x, s.y);
    });
    ctx.stroke();
  } else if (e.type === 'text') {
    const s = w2s(e.x, e.y);
    ctx.font = 'bold 14px sans-serif';
    ctx.fillText(e.text, s.x, s.y);
  }
  ctx.setLineDash([]);
}

function render() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawGrid();

  state.entities.forEach(e => {
    if (state.layers[e.layer]?.visible) drawEntity(e, false);
  });

  if (iactGuides.length) {
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.55)';
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);
    iactGuides.forEach(g => {
      const a = w2s(g.x1, g.y1), b = w2s(g.x2, g.y2);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    });
    ctx.setLineDash([]);
  }

  if (draft.length > 0) {
    const p0 = draft[draft.length - 1];
    const p1 = cursorWorld;
    if (state.tool === 'line' || state.tool === 'dim') {
      drawEntity({ type: state.tool, x1: p0.x, y1: p0.y, x2: p1.x, y2: p1.y }, true);
    } else if (state.tool === 'rect') {
      drawEntity({ type: 'rect', x1: p0.x, y1: p0.y, x2: p1.x, y2: p1.y }, true);
    } else if (state.tool === 'circle') {
      drawEntity({ type: 'circle', cx: p0.x, cy: p0.y, r: Math.hypot(p1.x - p0.x, p1.y - p0.y) }, true);
    } else if (state.tool === 'pline') {
      drawEntity({ type: 'pline', pts: [...draft, p1] }, true);
    } else if (state.tool === 'arc' && draft.length >= 1) {
      const c = draft[0];
      const r = Math.hypot(draft[1]?.x - c.x || p1.x - c.x, draft[1]?.y - c.y || p1.y - c.y);
      drawEntity({ type: 'circle', cx: c.x, cy: c.y, r }, true);
    }
  }

  if (activeSnap) {
    const s = w2s(activeSnap.x, activeSnap.y);
    ctx.strokeStyle = '#22c55e';
    ctx.lineWidth = 2;
    ctx.strokeRect(s.x - 5, s.y - 5, 10, 10);
  }
}

/* --- 3D & 4D ENGINE --- */
function open3DView(show4dBar) {
  view3dState.open = true;
  if (show4dBar) view3dState.progress4d = 0;
  else view3dState.progress4d = 100;
  document.getElementById('slider4d').value = view3dState.progress4d;
  document.getElementById('view3d').classList.add('active');
  document.getElementById('panel4d').style.display = show4dBar ? 'block' : 'none';
  const c3 = document.getElementById('canvas3d');
  c3.width = c3.parentElement.clientWidth;
  c3.height = c3.parentElement.clientHeight;
  update4DLabel();
  render3D();
}

function close3DView() {
  view3dState.open = false;
  document.getElementById('view3d').classList.remove('active');
  render();
}

function setProgress4D(val) {
  view3dState.progress4d = Math.max(0, Math.min(100, Number(val)));
  document.getElementById('slider4d').value = view3dState.progress4d;
  update4DLabel();
  render3D();
}

function update4DLabel() {
  const p = view3dState.progress4d;
  let stage = 'ފުރިހަމަ 3D';
  if (p === 0) stage = 'ހުސްބިން (0%)';
  else if (p <= 25) stage = 'ބިންގާ / ފައުންޑޭޝަން';
  else if (p <= 55) stage = 'ތަނބުތަކާއި އޮނިގަނޑު';
  else if (p < 100) stage = 'ފާރުތައް އުފުލުން';
  document.getElementById('stageLabel4d').textContent = `${p}% — ${stage}`;
}

function project3D(x, y, z, cx, cy, w, h) {
  const dx = x - cx;
  const dy = y - cy;
  const dz = z;

  const cosY = Math.cos(view3dState.yaw);
  const sinY = Math.sin(view3dState.yaw);
  const rx = dx * cosY - dy * sinY;
  const ry = dx * sinY + dy * cosY;

  const cosP = Math.cos(view3dState.pitch);
  const sinP = Math.sin(view3dState.pitch);
  const py = ry * cosP - dz * sinP;
  const pz = ry * sinP + dz * cosP;

  const fov = Math.min(w, h) * 0.9;
  const depth = Math.max(20, view3dState.dist + py);
  const scale = fov / depth;

  return {
    sx: w / 2 + rx * scale,
    sy: h / 2 - pz * scale
  };
}

function draw3DSegment(ctx3, x1, y1, z1, x2, y2, z2, cx, cy, w, h, color, lineWidth = 2) {
  const a = project3D(x1, y1, z1, cx, cy, w, h);
  const b = project3D(x2, y2, z2, cx, cy, w, h);
  ctx3.strokeStyle = color;
  ctx3.lineWidth = lineWidth;
  ctx3.beginPath();
  ctx3.moveTo(a.sx, a.sy);
  ctx3.lineTo(b.sx, b.sy);
  ctx3.stroke();
}

function draw3DWallQuad(ctx3, x1, y1, x2, y2, zBot, zTop, cx, cy, w, h, fillColor, strokeColor) {
  if (zTop <= zBot) return;
  const p1 = project3D(x1, y1, zBot, cx, cy, w, h);
  const p2 = project3D(x2, y2, zBot, cx, cy, w, h);
  const p3 = project3D(x2, y2, zTop, cx, cy, w, h);
  const p4 = project3D(x1, y1, zTop, cx, cy, w, h);

  ctx3.fillStyle = fillColor;
  ctx3.strokeStyle = strokeColor;
  ctx3.lineWidth = 1.4;
  ctx3.beginPath();
  ctx3.moveTo(p1.sx, p1.sy);
  ctx3.lineTo(p2.sx, p2.sy);
  ctx3.lineTo(p3.sx, p3.sy);
  ctx3.lineTo(p4.sx, p4.sy);
  ctx3.closePath();
  ctx3.fill();
  ctx3.stroke();
}

function render3D() {
  const c3 = document.getElementById('canvas3d');
  if (!c3 || !view3dState.open) return;
  const ctx3 = c3.getContext('2d');
  const w = c3.width, h = c3.height;
  ctx3.clearRect(0, 0, w, h);

  const wallH = Math.max(2, parseFloat(document.getElementById('wallHeightInp')?.value || '10'));
  const p4 = view3dState.progress4d / 100;

  let minX = -25, minY = -25, maxX = 25, maxY = 25;
  const verts = getAllVertices();
  if (verts.length) {
    minX = Infinity; minY = Infinity; maxX = -Infinity; maxY = -Infinity;
    verts.forEach(v => {
      minX = Math.min(minX, v.x); minY = Math.min(minY, v.y);
      maxX = Math.max(maxX, v.x); maxY = Math.max(maxY, v.y);
    });
  }
  const cx = (minX + maxX) / 2;
  const cy = (minY + maxY) / 2;

  // Ground grid
  ctx3.strokeStyle = '#131c2e';
  ctx3.lineWidth = 1;
  for (let gx = Math.floor(cx - 35); gx <= Math.ceil(cx + 35); gx += 5) {
    draw3DSegment(ctx3, gx, cy - 35, 0, gx, cy + 35, 0, cx, cy, w, h, '#131c2e', 1);
  }
  for (let gy = Math.floor(cy - 35); gy <= Math.ceil(cy + 35); gy += 5) {
    draw3DSegment(ctx3, cx - 35, gy, 0, cx + 35, gy, 0, cx, cy, w, h, '#131c2e', 1);
  }

  // 4D Stage 1 (0% - 25%): Base / Foundation slab
  const baseFactor = Math.min(1, p4 / 0.25);
  if (baseFactor > 0) {
    const slabZ = 0.4 * baseFactor;
    draw3DWallQuad(ctx3, minX, minY, maxX, minY, 0, slabZ, cx, cy, w, h, 'rgba(34,197,94,0.22)', '#22c55e');
    draw3DWallQuad(ctx3, maxX, minY, maxX, maxY, 0, slabZ, cx, cy, w, h, 'rgba(34,197,94,0.22)', '#22c55e');
    draw3DWallQuad(ctx3, maxX, maxY, minX, maxY, 0, slabZ, cx, cy, w, h, 'rgba(34,197,94,0.22)', '#22c55e');
    draw3DWallQuad(ctx3, minX, maxY, minX, minY, 0, slabZ, cx, cy, w, h, 'rgba(34,197,94,0.22)', '#22c55e');
  }

  // 4D Stage 2 (25% - 55%): Structural columns
  const colFactor = Math.max(0, Math.min(1, (p4 - 0.25) / 0.30));
  if (colFactor > 0) {
    const ch = wallH * colFactor;
    const cols = [[minX, minY], [maxX, minY], [maxX, maxY], [minX, maxY]];
    cols.forEach(([x, y]) => {
      draw3DSegment(ctx3, x, y, 0, x, y, ch, cx, cy, w, h, '#f59e0b', 4);
    });
  }

  // 4D Stage 3 (55% - 100%): Walls & circular elements
  const wallFactor = Math.max(0, Math.min(1, (p4 - 0.55) / 0.45));
  if (wallFactor > 0) {
    const curH = wallH * wallFactor;
    state.entities.forEach(e => {
      if (!state.layers[e.layer]?.visible) return;
      const col = state.layers[e.layer]?.color || '#38bdf8';
      const fill = 'rgba(56, 189, 248, 0.16)';

      if (e.type === 'line') {
        draw3DWallQuad(ctx3, e.x1, e.y1, e.x2, e.y2, 0, curH, cx, cy, w, h, fill, col);
      } else if (e.type === 'rect') {
        const pts = [
          [e.x1, e.y1], [e.x2, e.y1],
          [e.x2, e.y2], [e.x1, e.y2]
        ];
        for (let i = 0; i < 4; i++) {
          const [ax, ay] = pts[i];
          const [bx, by] = pts[(i + 1) % 4];
          draw3DWallQuad(ctx3, ax, ay, bx, by, 0, curH, cx, cy, w, h, fill, col);
        }
      } else if (e.type === 'circle') {
        const segs = 28;
        for (let i = 0; i < segs; i++) {
          const a1 = (i / segs) * Math.PI * 2;
          const a2 = ((i + 1) / segs) * Math.PI * 2;
          const x1 = e.cx + e.r * Math.cos(a1), y1 = e.cy + e.r * Math.sin(a1);
          const x2 = e.cx + e.r * Math.cos(a2), y2 = e.cy + e.r * Math.sin(a2);
          draw3DWallQuad(ctx3, x1, y1, x2, y2, 0, curH, cx, cy, w, h, fill, col);
        }
      } else if (e.type === 'pline') {
        for (let i = 1; i < e.pts.length; i++) {
          draw3DWallQuad(ctx3, e.pts[i - 1].x, e.pts[i - 1].y, e.pts[i].x, e.pts[i].y, 0, curH, cx, cy, w, h, fill, col);
        }
      }
    });
  }
}

const c3El = document.getElementById('canvas3d');
c3El.addEventListener('pointerdown', ev => {
  view3dState.dragging = true;
  view3dState.lastX = ev.clientX;
  view3dState.lastY = ev.clientY;
});
c3El.addEventListener('pointermove', ev => {
  if (!view3dState.dragging) return;
  const dx = ev.clientX - view3dState.lastX;
  const dy = ev.clientY - view3dState.lastY;
  view3dState.lastX = ev.clientX;
  view3dState.lastY = ev.clientY;
  view3dState.yaw += dx * 0.012;
  view3dState.pitch = Math.max(-1.2, Math.min(1.3, view3dState.pitch + dy * 0.012));
  render3D();
});
c3El.addEventListener('pointerup', () => { view3dState.dragging = false; });
c3El.addEventListener('wheel', ev => {
  ev.preventDefault();
  view3dState.dist = Math.max(20, Math.min(220, view3dState.dist + (ev.deltaY > 0 ? 8 : -8)));
  render3D();
}, { passive: false });

/* --- BOQ (MATERIAL ESTIMATION) --- */
function openBOQ() {
  const wallH = Math.max(2, parseFloat(document.getElementById('wallHeightInp')?.value || '10'));
  let totalLen = 0;

  state.entities.forEach(e => {
    if (!state.layers[e.layer]?.visible) return;
    if (e.type === 'line') {
      totalLen += Math.hypot(e.x2 - e.x1, e.y2 - e.y1);
    } else if (e.type === 'rect') {
      totalLen += 2 * (Math.abs(e.x2 - e.x1) + Math.abs(e.y2 - e.y1));
    } else if (e.type === 'circle') {
      totalLen += 2 * Math.PI * e.r;
    } else if (e.type === 'pline') {
      for (let i = 1; i < e.pts.length; i++) {
        totalLen += Math.hypot(e.pts[i].x - e.pts[i - 1].x, e.pts[i].y - e.pts[i - 1].y);
      }
    }
  });

  const u = unitDv();
  const wallArea = totalLen * wallH;
  // Standard masonry estimation per sq.ft / sq.m
  const blocks = Math.ceil(wallArea * 1.15);
  const cementBags = Math.ceil(wallArea * 0.08);
  const sandCubic = (wallArea * 0.014).toFixed(2);

  document.getElementById('boqContent').innerHTML = `
    <table class="boq-table">
      <tr><th>ބާވަތް</th><th>މިންވަރު</th></tr>
      <tr><td>ޖުމްލަ ފާރު / ރޮނގުގެ ދިގުމިން</td><td><b>${totalLen.toFixed(2)}</b> ${u}</td></tr>
      <tr><td>ފާރުގެ އުސްމިން</td><td><b>${wallH.toFixed(2)}</b> ${u}</td></tr>
      <tr><td>ޖުމްލަ ފާރު އޭރިއާ</td><td><b>${wallArea.toFixed(2)}</b> އަކަ ${u}</td></tr>
      <tr><td>ލަފާކުރެވޭ ގައު (15% އިތުރާއެކު)</td><td><b>${blocks.toLocaleString()}</b> ގައު</td></tr>
      <tr><td>ލަފާކުރެވޭ ސިމެންތި</td><td><b>${cementBags.toLocaleString()}</b> ބަސްތާ</td></tr>
      <tr><td>ލަފާކުރެވޭ ވެލި</td><td><b>${sandCubic}</b> ކިއުބިކް ${u}</td></tr>
    </table>
  `;
  document.getElementById('boqModal').classList.add('open');
}

function closeBOQ() {
  document.getElementById('boqModal').classList.remove('open');
}

function downloadFile(filename, content, mime) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([content], { type: mime }));
  a.download = filename;
  a.click();
}

function exportDXF() {
  let dxf = "0\nSECTION\n2\nENTITIES\n";
  state.entities.forEach(e => {
    if (e.type === 'line' || e.type === 'dim') {
      dxf += `0\nLINE\n8\n${e.layer}\n10\n${e.x1}\n20\n${e.y1}\n30\n0\n11\n${e.x2}\n21\n${e.y2}\n31\n0\n`;
    } else if (e.type === 'circle') {
      dxf += `0\nCIRCLE\n8\n${e.layer}\n10\n${e.cx}\n20\n${e.cy}\n30\n0\n40\n${e.r}\n`;
    } else if (e.type === 'rect') {
      const pts = [[e.x1,e.y1],[e.x2,e.y1],[e.x2,e.y2],[e.x1,e.y2],[e.x1,e.y1]];
      for (let i = 0; i < 4; i++) {
        dxf += `0\nLINE\n8\n${e.layer}\n10\n${pts[i][0]}\n20\n${pts[i][1]}\n30\n0\n11\n${pts[i+1][0]}\n21\n${pts[i+1][1]}\n31\n0\n`;
      }
    } else if (e.type === 'pline') {
      for (let i = 1; i < e.pts.length; i++) {
        dxf += `0\nLINE\n8\n${e.layer}\n10\n${e.pts[i-1].x}\n20\n${e.pts[i-1].y}\n30\n0\n11\n${e.pts[i].x}\n21\n${e.pts[i].y}\n31\n0\n`;
      }
    } else if (e.type === 'text') {
      dxf += `0\nTEXT\n8\n${e.layer}\n10\n${e.x}\n20\n${e.y}\n30\n0\n40\n1.0\n1\n${e.text}\n`;
    }
  });
  dxf += "0\nENDSEC\n0\nEOF\n";
  downloadFile('IACT_CAD_Drawing.dxf', dxf, 'application/dxf');
  toast('DXF ފައިލް ޑައުންލޯޑް ވެއްޖެ');
}

function exportSVG() {
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -60 120 120" style="background:#090d16">\n`;
  state.entities.forEach(e => {
    const c = state.layers[e.layer]?.color || '#38bdf8';
    if (e.type === 'line' || e.type === 'dim') {
      svg += `<line x1="${e.x1}" y1="${-e.y1}" x2="${e.x2}" y2="${-e.y2}" stroke="${c}" stroke-width="0.3"/>\n`;
    } else if (e.type === 'circle') {
      svg += `<circle cx="${e.cx}" cy="${-e.cy}" r="${e.r}" fill="none" stroke="${c}" stroke-width="0.3"/>\n`;
    } else if (e.type === 'rect') {
      svg += `<rect x="${Math.min(e.x1,e.x2)}" y="${-Math.max(e.y1,e.y2)}" width="${Math.abs(e.x2-e.x1)}" height="${Math.abs(e.y2-e.y1)}" fill="none" stroke="${c}" stroke-width="0.3"/>\n`;
    }
  });
  svg += `</svg>`;
  downloadFile('IACT_CAD_Drawing.svg', svg, 'image/svg+xml');
  toast('SVG ފޮޓޯ ޑައުންލޯޑް ވެއްޖެ');
}

function saveJSON() {
  downloadFile('IACT_CAD_Project.json', JSON.stringify(state, null, 2), 'application/json');
}

function loadJSON(ev) {
  const f = ev.target.files[0];
  if (!f) return;
  const r = new FileReader();
  r.onload = () => {
    try {
      const parsed = JSON.parse(r.result);
      if (parsed && Array.isArray(parsed.entities)) {
        state.entities = parsed.entities;
        saveLocal(); zoomFit(); toast('ޕްރޮޖެކްޓް ހުޅުވިއްޖެ');
      }
    } catch (e) { toast('ފައިލް ރަނގަޅެއް ނޫން'); }
  };
  r.readAsText(f);
}

loadLocal();
resize();
</script>
</body>
</html>
"""

class CADHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"IACT-CAD running on port {port}")
    HTTPServer(("0.0.0.0", port), CADHandler).serve_forever()

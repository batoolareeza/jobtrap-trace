"""Editorial forensic UI theme, pointer sparkle trail, interactive visuals, and clickable card routing."""
import html
import json
import re
from typing import Any

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

:root {
  --jt-burgundy: #5A122B;
  --jt-burgundy-dark: #350817;
  --jt-cream: #FAF7F2;
  --jt-ink: #1F171A;
  --jt-muted: #6A5D62;
  --jt-gold: #C88A2E;
}

.stApp {
  background: radial-gradient(circle at 12% 8%, #FFFDF9 0%, #FAF7F2 55%, #F3ECE3 100%);
  color: var(--jt-ink);
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
}

h1, h2, h3, .jt-serif {
  font-family: 'Cormorant Garamond', Georgia, serif !important;
  letter-spacing: -0.01em;
  color: var(--jt-burgundy-dark);
}

/* Pastel capability cards with click-to-navigate */
.jt-card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(205px, 1fr));
  gap: 16px;
  margin: 0.65rem 0 1.25rem 0;
}

.jt-card {
  position: relative;
  border-radius: 22px;
  padding: 20px 18px 18px 18px;
  min-height: 152px;
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease;
  box-shadow: 0 6px 18px rgba(53, 8, 23, 0.06);
  overflow: hidden;
  cursor: pointer;
  user-select: none;
}

.jt-card:hover {
  transform: translateY(-6px) scale(1.035);
  box-shadow: 0 18px 34px rgba(90, 18, 43, 0.16);
}

.jt-card-badge {
  position: absolute;
  top: 14px;
  right: 14px;
  width: 30px;
  height: 30px;
  border-radius: 999px;
  background: rgba(31, 23, 26, 0.10);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: #2B2125;
  transition: transform 0.25s ease, background 0.25s ease;
}

.jt-card:hover .jt-card-badge {
  transform: scale(1.15) rotate(12deg);
  background: rgba(90, 18, 43, 0.18);
}

.jt-card-title {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 1.45rem;
  font-weight: 600;
  line-height: 1.12;
  margin: 6px 32px 8px 0;
  color: #1F171A;
}

.jt-card-desc {
  font-size: 0.84rem;
  line-height: 1.40;
  color: #463A3F;
  margin: 0;
}

.jt-rose { background: #F4CFD3; }
.jt-sage { background: #DCF2CD; }
.jt-sky { background: #CFE8F7; }
.jt-lavender { background: #D3CCF6; }
.jt-amber { background: #F3EBC9; }

/* Forensic telemetry & clue pills */
.jt-pipeline-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 0.4rem 0 1rem 0;
}

.jt-step-pill {
  background: #FFFFFF;
  border: 1px solid rgba(90, 18, 43, 0.14);
  border-radius: 999px;
  padding: 6px 13px;
  font-size: 0.80rem;
  font-weight: 500;
  color: #350817;
  box-shadow: 0 2px 8px rgba(53, 8, 23, 0.04);
}

.jt-step-pill.done {
  background: #DCF2CD;
  border-color: #77B05A;
  color: #1E4612;
}

.jt-step-pill.warn {
  background: #F4CFD3;
  border-color: #B4414E;
  color: #5A122B;
}

.jt-clue-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 0.4rem 0 0.8rem 0;
}

.jt-clue {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 999px;
  font-size: 0.80rem;
  font-weight: 600;
  border: 1px solid rgba(31, 23, 26, 0.12);
}

.jt-clue-phone { background: #F4CFD3; color: #5A122B; }
.jt-clue-whatsapp { background: #DCF2CD; color: #1E4612; }
.jt-clue-wallet { background: #F3EBC9; color: #614308; }
.jt-clue-iban { background: #D3CCF6; color: #311F6E; }
.jt-clue-email { background: #CFE8F7; color: #114366; }
.jt-clue-domain { background: #EFE7DE; color: #3D3135; }

.jt-highlight-box {
  background: #FFFFFF;
  border: 1px solid rgba(90, 18, 43, 0.14);
  border-radius: 16px;
  padding: 16px 18px;
  line-height: 1.65;
  font-size: 0.94rem;
  color: #1F171A;
  box-shadow: 0 4px 14px rgba(53, 8, 23, 0.04);
}

.jt-mark-flag {
  background: #F4CFD3;
  color: #5A122B;
  padding: 1px 6px;
  border-radius: 6px;
  font-weight: 600;
  border-bottom: 2px solid #9E2146;
}

.jt-bar-row {
  margin-bottom: 8px;
}

.jt-bar-label {
  display: flex;
  justify-content: space-between;
  font-size: 0.82rem;
  font-weight: 500;
  margin-bottom: 3px;
}

.jt-bar-track {
  height: 8px;
  background: #EAE1D7;
  border-radius: 999px;
  overflow: hidden;
}

.jt-bar-fill {
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #7A1C3E, #C88A2E);
}

/* Whimsical pastel-gradient border & corner charms for the Check Ad / Upload / URL zone */
.jt-workbench-banner {
  position: relative;
  border: 2px solid transparent;
  border-radius: 24px;
  padding: 18px 22px 16px 22px;
  margin: 0.25rem 0 0.9rem 0;
  background:
    linear-gradient(135deg, rgba(255, 253, 249, 0.96), rgba(250, 243, 236, 0.96)) padding-box,
    linear-gradient(120deg, #F4CFD3, #C88A2E, #CFE8F7, #D3CCF6, #DCF2CD) border-box;
  box-shadow: 0 10px 26px rgba(90, 18, 43, 0.08);
  overflow: hidden;
}

.jt-workbench-banner::before {
  content: "✦";
  position: absolute;
  top: 10px;
  right: 16px;
  font-size: 18px;
  color: #C88A2E;
  animation: jtFloat 3.4s ease-in-out infinite;
}

.jt-workbench-banner::after {
  content: "✧";
  position: absolute;
  bottom: 10px;
  right: 42px;
  font-size: 15px;
  color: #7A1C3E;
  animation: jtFloat 4.2s ease-in-out infinite reverse;
}

@keyframes jtFloat {
  0%, 100% { transform: translateY(0px) rotate(0deg); opacity: 0.75; }
  50% { transform: translateY(-4px) rotate(15deg); opacity: 1; }
}

.jt-charm-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.jt-charm {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.76rem;
  font-weight: 600;
  padding: 4px 11px;
  border-radius: 999px;
  background: #FFFFFF;
  border: 1px dashed rgba(90, 18, 43, 0.25);
  color: #4A0E24;
}

/* Whimsical gradient & dashed borders on paste box, URL box, and flyer uploader */
[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input {
  border-radius: 18px !important;
  border: 2px solid transparent !important;
  background:
    linear-gradient(#FFFDF9, #FFFDF9) padding-box,
    linear-gradient(125deg, #F4CFD3, #C88A2E, #CFE8F7, #D3CCF6) border-box !important;
  box-shadow: 0 6px 18px rgba(90, 18, 43, 0.06) !important;
  padding: 14px 16px !important;
  transition: box-shadow 0.25s ease, transform 0.25s ease !important;
}

[data-testid="stTextArea"] textarea:focus,
[data-testid="stTextInput"] input:focus {
  box-shadow: 0 10px 26px rgba(200, 138, 46, 0.20), 0 0 0 3px rgba(244, 207, 211, 0.55) !important;
}

[data-testid="stFileUploader"] section {
  border-radius: 22px !important;
  border: 2px dashed rgba(90, 18, 43, 0.38) !important;
  background: linear-gradient(135deg, #FFFDF9 0%, #FDF2F4 52%, #F3F8FC 100%) !important;
  padding: 20px 18px !important;
  box-shadow: 0 8px 22px rgba(90, 18, 43, 0.07) !important;
  transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease !important;
}

[data-testid="stFileUploader"] section:hover {
  transform: translateY(-2px);
  border-color: #C88A2E !important;
  box-shadow: 0 14px 30px rgba(200, 138, 46, 0.16) !important;
}

[data-testid="stMetric"] {
  background: #FFFFFF;
  border: 1px solid rgba(90, 18, 43, 0.10);
  border-radius: 18px;
  padding: 14px 18px;
  box-shadow: 0 4px 14px rgba(53, 8, 23, 0.04);
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

[data-testid="stMetric"]:hover {
  transform: translateY(-3px) scale(1.02);
  box-shadow: 0 12px 24px rgba(90, 18, 43, 0.12);
}

.stTabs [data-baseweb="tab-list"] {
  gap: 10px;
}

.stTabs [data-baseweb="tab"] {
  background: #EFE7DE;
  border-radius: 999px;
  padding: 8px 18px;
  font-weight: 500;
  transition: transform 0.2s ease, background 0.2s ease;
}

.stTabs [aria-selected="true"] {
  background: var(--jt-burgundy) !important;
  color: #FFFFFF !important;
}

.stButton > button[kind="primary"] {
  background: var(--jt-burgundy);
  border-color: var(--jt-burgundy);
  border-radius: 999px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.stButton > button[kind="primary"]:hover {
  transform: scale(1.03);
  box-shadow: 0 8px 18px rgba(90, 18, 43, 0.25);
}
</style>
"""


HERO_SHOWCASE_HTML = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');
* { box-sizing: border-box; }
body {
  margin: 0;
  background: transparent;
  font-family: 'Inter', system-ui, sans-serif;
  overflow: hidden;
}
.hero {
  position: relative;
  height: 410px;
  border-radius: 26px;
  background: radial-gradient(circle at 50% 25%, #751D3D 0%, #4A0E24 52%, #240612 100%);
  color: #FAF7F2;
  overflow: hidden;
  padding: 24px 28px 18px 28px;
  box-shadow: 0 18px 40px rgba(36, 6, 18, 0.24);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
#netCanvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
.topbar {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: rgba(250, 247, 242, 0.80);
}
.pill {
  background: rgba(250, 247, 242, 0.14);
  border: 1px solid rgba(250, 247, 242, 0.25);
  padding: 5px 12px;
  border-radius: 999px;
  backdrop-filter: blur(6px);
}
.center-copy {
  position: relative;
  z-index: 2;
  text-align: center;
  margin-top: 2px;
}
.center-copy h1 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 42px;
  font-weight: 600;
  letter-spacing: 0.06em;
  margin: 0;
  color: #FAF7F2;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}
.center-copy p {
  margin: 6px auto 0 auto;
  max-width: 660px;
  font-size: 13.5px;
  color: rgba(250, 247, 242, 0.88);
}
.deck {
  position: relative;
  z-index: 2;
  display: flex;
  justify-content: center;
  align-items: flex-end;
  gap: 14px;
  padding: 8px 6px 6px 6px;
}
.mini-card {
  position: relative;
  width: 178px;
  height: 178px;
  border-radius: 20px;
  padding: 16px 15px;
  color: #1F171A;
  box-shadow: 0 14px 28px rgba(15, 4, 8, 0.32);
  transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.34s ease;
  cursor: pointer;
  flex-shrink: 0;
}
.mini-card:nth-child(1) { background: #F4CFD3; transform: rotate(-6deg) translateY(10px); }
.mini-card:nth-child(2) { background: #DCF2CD; transform: rotate(-2.5deg) translateY(2px); }
.mini-card:nth-child(3) { background: #CFE8F7; transform: rotate(0deg) translateY(-4px); }
.mini-card:nth-child(4) { background: #F3EBC9; transform: rotate(2.5deg) translateY(2px); }
.mini-card:nth-child(5) { background: #D3CCF6; transform: rotate(6deg) translateY(10px); }
.mini-card:hover {
  transform: rotate(0deg) translateY(-14px) scale(1.10) !important;
  box-shadow: 0 24px 44px rgba(0, 0, 0, 0.44);
  z-index: 10;
}
.badge {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 26px;
  height: 26px;
  border-radius: 999px;
  background: rgba(31, 23, 26, 0.12);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  transition: transform 0.25s ease;
}
.mini-card:hover .badge { transform: scale(1.18) rotate(12deg); }
.mini-card h3 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 21px;
  font-weight: 700;
  line-height: 1.08;
  margin: 14px 20px 8px 0;
}
.mini-card p {
  font-size: 11.5px;
  line-height: 1.35;
  color: #3D3135;
  margin: 0;
}
</style>
</head>
<body>
<div class="hero" id="hero">
  <canvas id="netCanvas"></canvas>
  <div class="topbar">
    <span class="pill">Air University · NCSA</span>
    <span>JobTrap Trace · Click Any Card To Jump</span>
    <span class="pill">Risk, Never Verdict</span>
  </div>
  <div class="center-copy">
    <h1>TRACE &middot; THE &middot; TRAP</h1>
    <p>Follow the phone numbers, wallets, flyers, and BEOE licences behind fake overseas-job operations — click any card below to launch that tool.</p>
  </div>
  <div class="deck">
    <div class="mini-card" data-tab="0" data-mode="Fetch Public URL" data-anchor="jt-triage"><div class="badge">&#8599;</div><h3>Live Link &amp; Ad Triage</h3><p>Check suspicious links, WhatsApp posts, or Urdu/Roman Urdu listings.</p></div>
    <div class="mini-card" data-tab="0" data-mode="Upload Flyer Image" data-anchor="jt-triage"><div class="badge">&#8599;</div><h3>Flyer OCR &amp; pHash</h3><p>Read numbers printed on flyer images and catch recycled templates.</p></div>
    <div class="mini-card" data-tab="0" data-mode="Paste Ad Text" data-anchor="jt-triage"><div class="badge">&#8599;</div><h3>BEOE &amp; Red Flags</h3><p>Cross-check OEP numbers and match deceptive recruitment phrases.</p></div>
    <div class="mini-card" data-tab="1" data-anchor="jt-operations"><div class="badge">&#8599;</div><h3>Selector Graph</h3><p>Link ads via phones, EasyPaisa, JazzCash, IBANs &amp; cut giant blobs.</p></div>
    <div class="mini-card" data-tab="1" data-anchor="jt-case-export"><div class="badge">&#8599;</div><h3>STIX Case Files</h3><p>Blurred safe review, human audit log &amp; HTML / JSON / STIX 2.1 export.</p></div>
  </div>
</div>
<script>
const hero = document.getElementById('hero');
const canvas = document.getElementById('netCanvas');
const ctx = canvas.getContext('2d');
let w = 0, h = 0;
function resize() {
  w = canvas.width = hero.clientWidth;
  h = canvas.height = hero.clientHeight;
}
resize();
window.addEventListener('resize', resize);

function jumpToTarget(tabIdx, modeLabel, anchorId) {
  let doc;
  try { doc = window.parent.document; } catch (e) { return; }
  const tabs = doc.querySelectorAll('[data-baseweb="tab"]');
  if (tabs[tabIdx]) tabs[tabIdx].click();
  setTimeout(() => {
    if (modeLabel) {
      const labels = doc.querySelectorAll('[data-testid="stRadio"] label');
      for (const lbl of labels) {
        if ((lbl.innerText || '').trim().includes(modeLabel)) {
          lbl.click();
          break;
        }
      }
    }
    const target = anchorId ? doc.getElementById(anchorId) : null;
    if (target) {
      target.scrollIntoView({behavior: 'smooth', block: 'start'});
    } else if (tabs[tabIdx]) {
      tabs[tabIdx].scrollIntoView({behavior: 'smooth', block: 'start'});
    }
  }, 120);
}

document.querySelectorAll('.mini-card').forEach((card) => {
  card.addEventListener('click', () => {
    jumpToTarget(
      parseInt(card.dataset.tab || '0', 10),
      card.dataset.mode || '',
      card.dataset.anchor || ''
    );
  });
});

const nodes = Array.from({length: 28}, () => ({
  x: Math.random() * 1000, y: Math.random() * 400,
  vx: (Math.random() - 0.5) * 0.45, vy: (Math.random() - 0.5) * 0.45,
  r: 1.6 + Math.random() * 2.2
}));
const sparkles = [];
const mouse = {x: -999, y: -999, sx: -999, sy: -999};
const colors = ['#F7D08A', '#F4CFD3', '#CFE8F7', '#DCF2CD', '#FFFFFF'];

hero.addEventListener('mousemove', (e) => {
  const rect = hero.getBoundingClientRect();
  mouse.x = e.clientX - rect.left;
  mouse.y = e.clientY - rect.top;
  if (mouse.sx < 0) { mouse.sx = mouse.x; mouse.sy = mouse.y; }
  for (let i = 0; i < 3; i++) {
    sparkles.push({
      x: mouse.x + (Math.random() - 0.5) * 10,
      y: mouse.y + (Math.random() - 0.5) * 10,
      vx: (Math.random() - 0.5) * 1.4,
      vy: (Math.random() - 0.5) * 1.4 - 0.3,
      life: 1.0,
      size: 2.2 + Math.random() * 3.5,
      color: colors[Math.floor(Math.random() * colors.length)]
    });
  }
});
hero.addEventListener('mouseleave', () => { mouse.x = -999; mouse.y = -999; });

function drawStar(x, y, r, color, alpha) {
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.fillStyle = color;
  ctx.translate(x, y);
  ctx.beginPath();
  for (let i = 0; i < 4; i++) {
    ctx.rotate(Math.PI / 2);
    ctx.lineTo(0, -r);
    ctx.quadraticCurveTo(0, 0, r, 0);
  }
  ctx.fill();
  ctx.restore();
}

function tick() {
  ctx.clearRect(0, 0, w, h);
  mouse.sx += (mouse.x - mouse.sx) * 0.16;
  mouse.sy += (mouse.y - mouse.sy) * 0.16;

  for (const n of nodes) {
    n.x += n.vx; n.y += n.vy;
    if (n.x < 0 || n.x > w) n.vx *= -1;
    if (n.y < 0 || n.y > h) n.vy *= -1;
    if (mouse.x > 0) {
      const dx = n.x - mouse.sx, dy = n.y - mouse.sy;
      const d = Math.hypot(dx, dy);
      if (d < 130) {
        ctx.strokeStyle = `rgba(247, 208, 138, ${0.35 * (1 - d / 130)})`;
        ctx.beginPath(); ctx.moveTo(mouse.sx, mouse.sy); ctx.lineTo(n.x, n.y); ctx.stroke();
      }
    }
    ctx.fillStyle = 'rgba(250, 247, 242, 0.32)';
    ctx.beginPath(); ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2); ctx.fill();
  }
  for (let i = 0; i < nodes.length; i++) {
    for (let j = i + 1; j < nodes.length; j++) {
      const d = Math.hypot(nodes[i].x - nodes[j].x, nodes[i].y - nodes[j].y);
      if (d < 115) {
        ctx.strokeStyle = `rgba(250, 247, 242, ${0.12 * (1 - d / 115)})`;
        ctx.beginPath(); ctx.moveTo(nodes[i].x, nodes[i].y); ctx.lineTo(nodes[j].x, nodes[j].y); ctx.stroke();
      }
    }
  }
  if (mouse.x > 0) {
    // Soft sparkle dust only (no circle following the pointer)
  }
  for (let i = sparkles.length - 1; i >= 0; i--) {
    const s = sparkles[i];
    s.x += s.vx; s.y += s.vy; s.life -= 0.03;
    if (s.life <= 0) { sparkles.splice(i, 1); continue; }
    drawStar(s.x, s.y, s.size * s.life, s.color, s.life);
  }
  requestAnimationFrame(tick);
}
tick();
</script>
</body>
</html>
"""


SPARKLE_CURSOR_SCRIPT = """
<script>
(function() {
  let doc;
  try { doc = window.parent.document; } catch (e) { doc = document; }
  if (!doc) return;

  // Bind click redirects on .jt-card elements even across Streamlit reruns
  if (!doc.body.dataset.jtCardBound) {
    doc.body.dataset.jtCardBound = '1';
    doc.addEventListener('click', (ev) => {
      const card = ev.target && ev.target.closest ? ev.target.closest('.jt-card[data-tab]') : null;
      if (!card) return;
      const tabIdx = parseInt(card.dataset.tab || '0', 10);
      const modeLabel = card.dataset.mode || '';
      const anchorId = card.dataset.anchor || '';
      const tabs = doc.querySelectorAll('[data-baseweb="tab"]');
      if (tabs[tabIdx]) tabs[tabIdx].click();
      setTimeout(() => {
        if (modeLabel) {
          const labels = doc.querySelectorAll('[data-testid="stRadio"] label');
          for (const lbl of labels) {
            if ((lbl.innerText || '').trim().includes(modeLabel)) {
              lbl.click();
              break;
            }
          }
        }
        const target = anchorId ? doc.getElementById(anchorId) : null;
        if (target) target.scrollIntoView({behavior: 'smooth', block: 'start'});
      }, 120);
    });
  }

  const prev = doc.getElementById('jt-sparkle-canvas');
  if (prev && prev.dataset.ver === 'v2') return;
  if (prev) prev.remove();

  const canvas = doc.createElement('canvas');
  canvas.id = 'jt-sparkle-canvas';
  canvas.dataset.ver = 'v2';
  Object.assign(canvas.style, {
    position: 'fixed', inset: '0', width: '100vw', height: '100vh',
    pointerEvents: 'none', zIndex: '999999'
  });
  doc.body.appendChild(canvas);

  const ctx = canvas.getContext('2d');
  let w = 0, h = 0;
  function resize() {
    w = canvas.width = doc.documentElement.clientWidth;
    h = canvas.height = doc.documentElement.clientHeight;
  }
  resize();
  (window.parent || window).addEventListener('resize', resize);

  const trail = [];
  const colors = ['#7A1C3E', '#C88A2E', '#2B7A78', '#A663CC', '#D9534F'];

  doc.addEventListener('mousemove', (e) => {
    for (let i = 0; i < 2; i++) {
      trail.push({
        x: e.clientX + (Math.random() - 0.5) * 10,
        y: e.clientY + (Math.random() - 0.5) * 10,
        vx: (Math.random() - 0.5) * 1.1,
        vy: (Math.random() - 0.5) * 1.1 - 0.25,
        life: 1.0,
        size: 3 + Math.random() * 4.5,
        color: colors[Math.floor(Math.random() * colors.length)]
      });
    }
  }, {passive: true});

  function drawSparkle(x, y, r, color, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = color;
    ctx.translate(x, y);
    ctx.beginPath();
    for (let i = 0; i < 4; i++) {
      ctx.rotate(Math.PI / 2);
      ctx.lineTo(0, -r);
      ctx.quadraticCurveTo(0, 0, r, 0);
    }
    ctx.fill();
    ctx.restore();
  }

  function frame() {
    if (!doc.getElementById('jt-sparkle-canvas')) return;
    ctx.clearRect(0, 0, w, h);
    for (let i = trail.length - 1; i >= 0; i--) {
      const p = trail[i];
      p.x += p.vx; p.y += p.vy; p.life -= 0.032;
      if (p.life <= 0) { trail.splice(i, 1); continue; }
      drawSparkle(p.x, p.y, p.size * p.life, p.color, p.life * 0.85);
    }
    (window.parent || window).requestAnimationFrame(frame);
  }
  frame();
})();
</script>
"""


def feature_cards_html() -> str:
    """Return clickable pastel capability cards that redirect to the matching app section."""
    cards = [
        ("jt-rose", "0", "Paste Ad Text", "jt-triage", "Red-Flag Rules",
         "Checks English, Roman Urdu & Urdu cues like done base, dunki, and urgent fees."),
        ("jt-sage", "0", "Paste Ad Text", "jt-triage", "BEOE Licence Check",
         "Matches licence numbers and promoter names against the BEOE OEP list."),
        ("jt-sky", "0", "Upload Flyer Image", "jt-triage", "Flyer OCR & Clues",
         "Reads flyer text and pulls phones, WhatsApp, wallets, IBANs, emails & pHash."),
        ("jt-lavender", "1", "", "jt-operations", "Selector Graph & Guard",
         "Links ads into operations and cuts aggregator phones & stock flyers."),
        ("jt-amber", "1", "", "jt-case-export", "Human Audit & STIX",
         "Blurs flyers by default, logs sign-offs, and exports HTML / JSON / STIX 2.1."),
    ]
    items = "".join(
        f'<div class="jt-card {cls}" data-tab="{tab}" data-mode="{mode}" data-anchor="{anchor}">'
        f'<div class="jt-card-badge">&#8599;</div>'
        f'<div class="jt-card-title">{title}</div><p class="jt-card-desc">{desc}</p></div>'
        for cls, tab, mode, anchor, title, desc in cards
    )
    return f'<div class="jt-card-grid">{items}</div>'


def render_risk_gauge_svg(score: int, scheme_type: str, confidence: float) -> str:
    """Render an inline SVG semi-circular risk meter gauge (0-100)."""
    clamped = max(0, min(100, int(score)))
    color = "#B4233C" if clamped >= 50 else ("#C88A2E" if clamped >= 30 else "#2E7D32")
    verdict = "HIGH RISK INDICATORS" if clamped >= 50 else ("MODERATE INDICATORS" if clamped >= 30 else "LOW RISK")
    arc_len = 251.2
    offset = arc_len * (1.0 - clamped / 100.0)
    return f"""
    <div style="background:#FFFFFF;border:1px solid rgba(90,18,43,0.12);border-radius:20px;padding:16px;text-align:center;box-shadow:0 4px 14px rgba(53,8,23,0.05)">
      <svg viewBox="0 0 200 120" width="100%" style="max-width:230px">
        <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#EDE4DA" stroke-width="16" stroke-linecap="round"/>
        <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="{color}" stroke-width="16"
              stroke-linecap="round" stroke-dasharray="{arc_len}" stroke-dashoffset="{offset:.1f}"/>
        <text x="100" y="84" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif"
              font-size="38" font-weight="700" fill="#1F171A">{clamped}</text>
        <text x="100" y="106" text-anchor="middle" font-family="Inter, sans-serif"
              font-size="10.5" font-weight="600" fill="{color}">{verdict}</text>
      </svg>
      <div style="font-size:0.84rem;color:#463A3F;margin-top:4px">
        Possible scheme: <strong>{html.escape(scheme_type)}</strong> ({confidence:.0%})
      </div>
    </div>
    """


def render_signal_bars_html(flags: list[dict[str, Any]]) -> str:
    """Render horizontal contribution bars for matched red flags."""
    if not flags:
        return '<div class="jt-highlight-box">No red-flag patterns matched in this ad.</div>'
    rows = []
    for f in flags:
        w = int(f.get("weight", 0))
        pct = min(100, int(w * 2.5))
        name = html.escape(str(f.get("name", "")).replace("_", " ").title())
        snip = html.escape(str(f.get("snippet", "")))
        rows.append(
            f'<div class="jt-bar-row">'
            f'<div class="jt-bar-label"><span>{name} <span style="color:#6A5D62;font-weight:400">({snip})</span></span>'
            f'<span>+{w}</span></div>'
            f'<div class="jt-bar-track"><div class="jt-bar-fill" style="width:{pct}%"></div></div>'
            f'</div>'
        )
    return f'<div class="jt-highlight-box">{"".join(rows)}</div>'


def render_clue_pills_html(selectors: list[str]) -> str:
    """Render color-coded selector pills."""
    if not selectors:
        return '<div class="jt-clue-wrap"><span class="jt-clue jt-clue-domain">No contact selectors found</span></div>'
    pills = []
    for sel in selectors:
        kind = sel.split(":", 1)[0]
        cls = {
            "phone": "jt-clue-phone",
            "whatsapp": "jt-clue-whatsapp",
            "wallet": "jt-clue-wallet",
            "iban": "jt-clue-iban",
            "email": "jt-clue-email",
        }.get(kind, "jt-clue-domain")
        pills.append(f'<span class="jt-clue {cls}">{html.escape(sel)}</span>')
    return f'<div class="jt-clue-wrap">{"".join(pills)}</div>'


def render_highlighted_text_html(text: str, flags: list[dict[str, Any]]) -> str:
    """Highlight matched red-flag snippets inside the ad text safely."""
    snippets = [str(f.get("snippet", "")).strip() for f in flags if f.get("snippet") and not f["name"].startswith("beoe_") and f["name"] != "no_company_identity"]
    safe_text = html.escape(text or "")
    for snip in sorted(set(snippets), key=len, reverse=True):
        if len(snip) < 3:
            continue
        esc_snip = html.escape(snip)
        safe_text = re.sub(
            re.escape(esc_snip),
            lambda m: f'<span class="jt-mark-flag">{m.group(0)}</span>',
            safe_text,
            flags=re.I,
        )
    return f'<div class="jt-highlight-box">{safe_text.replace(chr(10), "<br>")}</div>'


def render_operation_graph_html(group: dict[str, Any], cut_edges: list[dict[str, Any]] | None = None) -> str:
    """Render an interactive canvas node-link graph for a candidate operation."""
    ad_nodes = sorted({f"ad:{aid}" for aid in group.get("ad_ids", [])})[:18]
    sel_nodes = sorted(set(group.get("selectors", [])))[:18]
    allowed = set(ad_nodes) | set(sel_nodes)

    edges = [
        {
            "source": e["ad_node"],
            "target": e["target_node"],
            "kind": e["kind"],
            "reason": e["reason"],
            "active": True,
        }
        for e in group.get("edges", [])
        if e["ad_node"] in allowed and e["target_node"] in allowed
    ]
    for e in (cut_edges or [])[:10]:
        if e["ad_node"] in allowed:
            edges.append({
                "source": e["ad_node"],
                "target": e["target_node"],
                "kind": e["kind"],
                "reason": e.get("cut_reason", "cut by giant-blob guard"),
                "active": False,
            })

    payload = json.dumps({"ads": ad_nodes, "selectors": sel_nodes, "edges": edges})
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
body {{ margin:0; font-family:Inter,system-ui,sans-serif; background:#240612; color:#FAF7F2; border-radius:20px; overflow:hidden; }}
#wrap {{ position:relative; width:100%; height:310px; background:radial-gradient(circle at 50% 45%, #4A0E24 0%, #240612 100%); }}
canvas {{ width:100%; height:100%; display:block; }}
#legend {{ position:absolute; top:10px; left:14px; font-size:11.5px; color:rgba(250,247,242,0.85); background:rgba(0,0,0,0.28); padding:5px 10px; border-radius:999px; }}
#tip {{ position:absolute; bottom:10px; left:14px; font-size:12px; color:#F7D08A; background:rgba(0,0,0,0.35); padding:5px 12px; border-radius:999px; }}
</style></head><body>
<div id="wrap">
  <canvas id="g"></canvas>
  <div id="legend">&#9679; Cream: Ads &nbsp;|&nbsp; &#9670; Gold/Pastel: Selectors &amp; pHash &nbsp;|&nbsp; Dashed: Guard-Cut Bridge</div>
  <div id="tip">Hover any node to inspect links</div>
</div>
<script>
const data = {payload};
const canvas = document.getElementById('g');
const tip = document.getElementById('tip');
const ctx = canvas.getContext('2d');
let W = 0, H = 0;
function resize() {{ W = canvas.width = canvas.clientWidth; H = canvas.height = canvas.clientHeight; }}
resize(); window.addEventListener('resize', resize);

const nodes = [];
const byId = {{}};
data.ads.forEach((id, i) => {{
  const a = (i / Math.max(1, data.ads.length)) * Math.PI * 2;
  const n = {{id, label: id.replace('ad:', ''), type:'ad', x: 180 + Math.cos(a)*95, y: 155 + Math.sin(a)*85, vx:0, vy:0}};
  nodes.push(n); byId[id] = n;
}});
data.selectors.forEach((id, i) => {{
  const a = (i / Math.max(1, data.selectors.length)) * Math.PI * 2;
  const n = {{id, label: id.slice(0, 26), type:'sel', x: 460 + Math.cos(a)*110, y: 155 + Math.sin(a)*90, vx:0, vy:0}};
  nodes.push(n); byId[id] = n;
}});

let hover = null;
canvas.addEventListener('mousemove', (e) => {{
  const r = canvas.getBoundingClientRect();
  const mx = e.clientX - r.left, my = e.clientY - r.top;
  hover = nodes.find(n => Math.hypot(n.x - mx, n.y - my) < 16) || null;
  tip.textContent = hover ? (hover.type === 'ad' ? 'Ad: ' : 'Selector: ') + hover.id : 'Hover any node to inspect links';
}});

function step() {{
  ctx.clearRect(0, 0, W, H);
  // Gentle circular anchor layout scaled to canvas width
  data.ads.forEach((id, i) => {{
    const a = (i / Math.max(1, data.ads.length)) * Math.PI * 2;
    const tx = W * 0.30 + Math.cos(a) * Math.min(115, W * 0.16);
    const ty = H * 0.50 + Math.sin(a) * Math.min(95, H * 0.30);
    byId[id].x += (tx - byId[id].x) * 0.1; byId[id].y += (ty - byId[id].y) * 0.1;
  }});
  data.selectors.forEach((id, i) => {{
    const a = (i / Math.max(1, data.selectors.length)) * Math.PI * 2;
    const tx = W * 0.70 + Math.cos(a) * Math.min(125, W * 0.18);
    const ty = H * 0.50 + Math.sin(a) * Math.min(95, H * 0.30);
    byId[id].x += (tx - byId[id].x) * 0.1; byId[id].y += (ty - byId[id].y) * 0.1;
  }});

  for (const e of data.edges) {{
    const s = byId[e.source], t = byId[e.target];
    if (!s || !t) continue;
    const hi = hover && (hover.id === s.id || hover.id === t.id);
    ctx.save();
    if (!e.active) ctx.setLineDash([5, 5]);
    ctx.strokeStyle = !e.active ? 'rgba(244, 102, 114, 0.65)' : (hi ? '#F7D08A' : 'rgba(250, 247, 242, 0.28)');
    ctx.lineWidth = hi ? 2.4 : 1.2;
    ctx.beginPath(); ctx.moveTo(s.x, s.y); ctx.lineTo(t.x, t.y); ctx.stroke();
    ctx.restore();
  }}
  for (const n of nodes) {{
    const hi = hover && hover.id === n.id;
    ctx.fillStyle = n.type === 'ad' ? '#FAF7F2' : '#F7D08A';
    ctx.beginPath();
    ctx.arc(n.x, n.y, hi ? 10 : 7, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = 'rgba(250,247,242,0.88)';
    ctx.font = '11px Inter, sans-serif';
    ctx.fillText(n.label, n.x + 11, n.y + 4);
  }}
  requestAnimationFrame(step);
}}
step();
</script></body></html>"""

"""Editorial forensic UI theme, pointer sparkle trail, and interactive card showcase."""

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

/* Pastel capability / metric cards matching the editorial rounded-badge look */
.jt-card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 16px;
  margin: 0.75rem 0 1.25rem 0;
}

.jt-card {
  position: relative;
  border-radius: 22px;
  padding: 22px 20px 20px 20px;
  min-height: 158px;
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease;
  box-shadow: 0 6px 18px rgba(53, 8, 23, 0.06);
  overflow: hidden;
  cursor: pointer;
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
  font-size: 1.5rem;
  font-weight: 600;
  line-height: 1.12;
  margin: 8px 32px 10px 0;
  color: #1F171A;
}

.jt-card-desc {
  font-size: 0.86rem;
  line-height: 1.42;
  color: #463A3F;
  margin: 0;
}

.jt-rose { background: #F4CFD3; }
.jt-sage { background: #DCF2CD; }
.jt-sky { background: #CFE8F7; }
.jt-lavender { background: #D3CCF6; }
.jt-amber { background: #F3EBC9; }
.jt-peach { background: #F5D9CD; }

/* Metric tiles + tabs polish */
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
  padding: 26px 28px 18px 28px;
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
  margin-top: 4px;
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
  max-width: 650px;
  font-size: 13.5px;
  color: rgba(250, 247, 242, 0.86);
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
    <span>JobTrap Trace · Pakistan Migration Scam Forensics</span>
    <span class="pill">Risk, Never Verdict</span>
  </div>
  <div class="center-copy">
    <h1>TRACE &middot; THE &middot; TRAP</h1>
    <p>Follow the phone numbers, wallets, flyers, and BEOE licences behind fake overseas-job operations — with forensic link graphs and human sign-off.</p>
  </div>
  <div class="deck">
    <div class="mini-card"><div class="badge">&#8599;</div><h3>Live Ad Triage</h3><p>Paste Urdu, Roman Urdu, English posts or URLs for instant red-flag risk.</p></div>
    <div class="mini-card"><div class="badge">&#8599;</div><h3>Flyer OCR &amp; pHash</h3><p>Read numbers printed on flyer images and catch recycled templates.</p></div>
    <div class="mini-card"><div class="badge">&#8599;</div><h3>BEOE Licence</h3><p>Cross-check OEP numbers and promoter names as an explainable signal.</p></div>
    <div class="mini-card"><div class="badge">&#8599;</div><h3>Selector Graph</h3><p>Link ads via phones, EasyPaisa, JazzCash, IBANs &amp; cut giant blobs.</p></div>
    <div class="mini-card"><div class="badge">&#8599;</div><h3>STIX Case Files</h3><p>Blurred safe review, human audit log &amp; HTML / JSON / STIX 2.1 export.</p></div>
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
    const grad = ctx.createRadialGradient(mouse.sx, mouse.sy, 2, mouse.sx, mouse.sy, 48);
    grad.addColorStop(0, 'rgba(247, 208, 138, 0.35)');
    grad.addColorStop(1, 'rgba(247, 208, 138, 0)');
    ctx.fillStyle = grad;
    ctx.beginPath(); ctx.arc(mouse.sx, mouse.sy, 48, 0, Math.PI * 2); ctx.fill();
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
  if (!doc || doc.getElementById('jt-sparkle-canvas')) return;

  const canvas = doc.createElement('canvas');
  canvas.id = 'jt-sparkle-canvas';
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

  const mouse = {x: -200, y: -200, sx: -200, sy: -200, active: false};
  const trail = [];
  const colors = ['#7A1C3E', '#C88A2E', '#2B7A78', '#A663CC', '#D9534F'];

  doc.addEventListener('mousemove', (e) => {
    mouse.x = e.clientX; mouse.y = e.clientY; mouse.active = true;
    if (mouse.sx < 0) { mouse.sx = mouse.x; mouse.sy = mouse.y; }
    for (let i = 0; i < 2; i++) {
      trail.push({
        x: mouse.x + (Math.random() - 0.5) * 8,
        y: mouse.y + (Math.random() - 0.5) * 8,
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
    ctx.clearRect(0, 0, w, h);
    if (mouse.active) {
      mouse.sx += (mouse.x - mouse.sx) * 0.20;
      mouse.sy += (mouse.y - mouse.sy) * 0.20;
      ctx.strokeStyle = 'rgba(90, 18, 43, 0.30)';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(mouse.sx, mouse.sy, 13, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = 'rgba(200, 138, 46, 0.55)';
      ctx.beginPath(); ctx.arc(mouse.sx, mouse.sy, 3, 0, Math.PI * 2); ctx.fill();
    }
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
    """Return interactive pastel feature cards styled after the reference layout."""
    cards = [
        ("jt-rose", "Red-Flag Rules", "Checks English, Roman Urdu & Urdu cues like done base, dunki, and urgent fees."),
        ("jt-sage", "BEOE Licence Check", "Matches licence numbers and promoter names against the BEOE OEP list."),
        ("jt-sky", "Selector Clues", "Pulls phones, WhatsApp, EasyPaisa, JazzCash, IBANs, emails, URLs & pHash."),
        ("jt-lavender", "Giant-Blob Guard", "Cuts aggregator phones and stock flyers without deleting underlying data."),
        ("jt-amber", "Human Sign-Off", "Blurs flyers by default, logs every decision, and exports HTML & STIX 2.1."),
    ]
    items = "".join(
        f'<div class="jt-card {cls}"><div class="jt-card-badge">&#8599;</div>'
        f'<div class="jt-card-title">{title}</div><p class="jt-card-desc">{desc}</p></div>'
        for cls, title, desc in cards
    )
    return f'<div class="jt-card-grid">{items}</div>'

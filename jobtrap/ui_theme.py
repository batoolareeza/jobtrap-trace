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

/* Open edge-to-edge layout without cramped box margins */
[data-testid="stHeader"] {
  background: transparent !important;
}

.block-container {
  padding-top: 0.4rem !important;
  padding-left: 2.2rem !important;
  padding-right: 2.2rem !important;
  max-width: 1360px !important;
}

[data-testid="stIFrame"], iframe {
  border: none !important;
  background: transparent !important;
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

/* Open editorial header + whimsical pastel borders on the paste/upload/URL inputs */
.jt-workbench-banner {
  position: relative;
  padding: 6px 4px 12px 4px;
  margin: 0.25rem 0 0.75rem 0;
  border-bottom: 1px dashed rgba(90, 18, 43, 0.22);
}

.jt-workbench-banner::before {
  content: "✦";
  position: absolute;
  top: 4px;
  right: 8px;
  font-size: 19px;
  color: #C88A2E;
  animation: jtFloat 3.4s ease-in-out infinite;
}

.jt-workbench-banner::after {
  content: "✧";
  position: absolute;
  top: 12px;
  right: 34px;
  font-size: 14px;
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

@media (max-width: 768px) {
  .block-container {
    padding-top: 0.25rem !important;
    padding-left: 0.75rem !important;
    padding-right: 0.75rem !important;
  }
  .jt-card-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }
  .jt-charm-row, .jt-pipeline-strip, .jt-clue-wrap {
    gap: 6px;
  }
  .jt-charm, .jt-step-pill, .jt-clue {
    font-size: 0.74rem;
    padding: 4px 10px;
  }
  .stTabs [data-baseweb="tab"] {
    padding: 7px 12px;
    font-size: 0.84rem;
  }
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
  min-height: 365px;
  border-radius: 0 0 36px 36px;
  background: linear-gradient(180deg, #350817 0%, #5A122B 58%, rgba(250, 247, 242, 0.0) 100%);
  color: #FAF7F2;
  overflow: visible;
  padding: 16px 22px 14px 22px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 14px;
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
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  font-size: 11px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: rgba(250, 247, 242, 0.82);
}
.pill {
  background: rgba(250, 247, 242, 0.14);
  border: 1px solid rgba(250, 247, 242, 0.25);
  padding: 4px 12px;
  border-radius: 999px;
  backdrop-filter: blur(6px);
}
.center-copy {
  position: relative;
  z-index: 3;
  text-align: center;
}
.center-copy h1 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: clamp(26px, 5vw, 40px);
  font-weight: 600;
  letter-spacing: 0.06em;
  margin: 0;
  color: #FAF7F2;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}

/* Interactive Before / After Comparison Slider */
.ba-wrap {
  position: relative;
  z-index: 3;
  width: min(980px, 100%);
  height: 224px;
  margin: 0 auto;
  border-radius: 24px;
  overflow: hidden;
  border: 1px solid rgba(250, 247, 242, 0.22);
  box-shadow: 0 22px 48px rgba(36, 6, 18, 0.22);
  cursor: ew-resize;
  user-select: none;
  touch-action: pan-y;
}
@media (max-width: 680px) {
  .hero { padding: 12px 10px; gap: 10px; min-height: 330px; }
  .ba-wrap { height: 220px; border-radius: 18px; }
  .ba-pane { grid-template-columns: 1fr !important; padding: 12px 14px !important; }
  .ba-pane svg { display: none; }
  .ba-title { font-size: 18px !important; }
  .ba-snippet { font-size: 11px !important; }
}
.ba-pane {
  position: absolute;
  inset: 0;
  padding: 16px 20px;
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 16px;
  align-items: center;
}
.ba-after {
  background: linear-gradient(135deg, #FFFDF9 0%, #F4EFE6 100%);
  color: #1F171A;
}
.ba-before {
  background: linear-gradient(135deg, #2D0916 0%, #19040C 100%);
  color: #FAF7F2;
  clip-path: inset(0 50% 0 0);
}
.ba-tag {
  display: inline-block;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  padding: 3px 10px;
  border-radius: 999px;
  margin-bottom: 6px;
}
.ba-before .ba-tag { background: rgba(244, 207, 211, 0.18); color: #F4CFD3; border: 1px solid rgba(244,207,211,0.35); }
.ba-after .ba-tag { background: #DCF2CD; color: #1E4612; border: 1px solid #8CC070; }
.ba-title {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 6px 0;
}
.ba-snippet {
  font-size: 12px;
  line-height: 1.45;
  opacity: 0.92;
  background: rgba(128, 128, 128, 0.10);
  padding: 8px 11px;
  border-radius: 12px;
}
.ba-chips { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
.ba-chip {
  font-size: 10.5px;
  font-weight: 600;
  padding: 3px 8px;
  border-radius: 999px;
}
.chip-bad { background: #F4CFD3; color: #5A122B; }
.chip-ok { background: #CFE8F7; color: #114366; }
.chip-gold { background: #F3EBC9; color: #614308; }
.ba-divider {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  width: 2px;
  background: #F7D08A;
  box-shadow: 0 0 12px rgba(247, 208, 138, 0.85);
  z-index: 6;
  pointer-events: none;
}
.ba-handle {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 36px;
  height: 36px;
  border-radius: 999px;
  background: #F7D08A;
  color: #350817;
  font-weight: 700;
  font-size: 13px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.45);
}

.deck {
  position: relative;
  z-index: 3;
  display: flex;
  justify-content: center;
  align-items: flex-end;
  gap: 12px;
  padding: 4px 6px 4px 6px;
}
.mini-card {
  position: relative;
  width: 168px;
  height: 146px;
  border-radius: 18px;
  padding: 13px 13px;
  color: #1F171A;
  box-shadow: 0 12px 24px rgba(15, 4, 8, 0.32);
  transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.34s ease;
  cursor: pointer;
  flex-shrink: 0;
}
.mini-card:nth-child(1) { background: #F4CFD3; transform: rotate(-5deg) translateY(8px); }
.mini-card:nth-child(2) { background: #DCF2CD; transform: rotate(-2deg) translateY(2px); }
.mini-card:nth-child(3) { background: #CFE8F7; transform: rotate(0deg) translateY(-3px); }
.mini-card:nth-child(4) { background: #F3EBC9; transform: rotate(2deg) translateY(2px); }
.mini-card:nth-child(5) { background: #D3CCF6; transform: rotate(5deg) translateY(8px); }
.mini-card:hover {
  transform: rotate(0deg) translateY(-12px) scale(1.08) !important;
  box-shadow: 0 22px 40px rgba(0, 0, 0, 0.44);
  z-index: 10;
}
.badge {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 24px;
  height: 24px;
  border-radius: 999px;
  background: rgba(31, 23, 26, 0.12);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  transition: transform 0.25s ease;
}
.mini-card:hover .badge { transform: scale(1.18) rotate(12deg); }
.mini-card h3 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 19px;
  font-weight: 700;
  line-height: 1.08;
  margin: 10px 20px 6px 0;
}
.mini-card p {
  font-size: 11px;
  line-height: 1.32;
  color: #3D3135;
  margin: 0;
}
</style>
</head>
<body>
<div class="hero" id="hero">
  <canvas id="netCanvas"></canvas>
  <div class="topbar">
    <span class="pill">Air University &middot; NCSA</span>
    <span class="pill">Risk, Never Verdict</span>
  </div>
  <div class="center-copy">
    <h1>TRACE &middot; THE &middot; TRAP</h1>
  </div>

  <div class="ba-wrap" id="baWrap" title="Drag or move cursor left and right">
    <div class="ba-pane ba-after">
      <div>
        <span class="ba-tag">After &middot; JobTrap Trace Output</span>
        <div class="ba-title">Linked Clues &amp; Clean Operation</div>
        <div class="ba-snippet">
          Normalized: <strong>+923035024577</strong> &middot; Scheme: <strong>done_base_visa (65%)</strong><br>
          Blob Guard: <strong>69.7% &rarr; 6.5%</strong> largest share &middot; Precision <strong>99.5%</strong>
        </div>
        <div class="ba-chips">
          <span class="ba-chip chip-bad">Risk 100 / 100</span>
          <span class="ba-chip chip-ok">BEOE Checked</span>
          <span class="ba-chip chip-gold">STIX 2.1 Ready</span>
        </div>
      </div>
      <svg viewBox="0 0 230 130" width="100%" height="130">
        <line x1="45" y1="35" x2="115" y2="35" stroke="#5A122B" stroke-width="2"/>
        <line x1="45" y1="95" x2="115" y2="35" stroke="#5A122B" stroke-width="2"/>
        <line x1="185" y1="95" x2="125" y2="95" stroke="#2B7A78" stroke-width="2"/>
        <line x1="115" y1="35" x2="125" y2="95" stroke="#D9534F" stroke-width="1.5" stroke-dasharray="4 4"/>
        <circle cx="45" cy="35" r="10" fill="#5A122B"/><circle cx="45" cy="95" r="10" fill="#5A122B"/>
        <circle cx="115" cy="35" r="12" fill="#C88A2E"/>
        <circle cx="185" cy="95" r="10" fill="#2B7A78"/><circle cx="125" cy="95" r="11" fill="#311F6E"/>
        <text x="115" y="18" font-size="9" text-anchor="middle" fill="#350817" font-weight="600">OP-001 (Isolated)</text>
        <text x="155" y="122" font-size="9" text-anchor="middle" fill="#2B7A78" font-weight="600">OP-002 (Separated)</text>
      </svg>
    </div>

    <div class="ba-pane ba-before" id="baBefore">
      <div>
        <span class="ba-tag">Before &middot; Raw Unlinked Ads</span>
        <div class="ba-title">Obfuscated Flyers &amp; Giant Blob</div>
        <div class="ba-snippet">
          &ldquo;URGENTTT Dubai! Done base visaaa, no interview. Whatsapp: O3O3 / 5O2 / 45 / 77&rdquo;<br>
          Aggregator phones &amp; stock flyers merge unrelated ads into one <strong>69.7% hairball</strong>.
        </div>
        <div class="ba-chips">
          <span class="ba-chip chip-bad">No OCR / Masking</span>
          <span class="ba-chip chip-gold">Unverified Licence</span>
        </div>
      </div>
      <svg viewBox="0 0 230 130" width="100%" height="130">
        <g stroke="rgba(244,207,211,0.38)" stroke-width="1.2">
          <line x1="40" y1="30" x2="115" y2="65"/><line x1="70" y1="105" x2="115" y2="65"/>
          <line x1="185" y1="30" x2="115" y2="65"/><line x1="190" y1="105" x2="115" y2="65"/>
          <line x1="40" y1="30" x2="185" y2="30"/><line x1="70" y1="105" x2="190" y2="105"/>
          <line x1="40" y1="30" x2="70" y2="105"/><line x1="185" y1="30" x2="190" y2="105"/>
        </g>
        <circle cx="115" cy="65" r="15" fill="#D9534F"/>
        <circle cx="40" cy="30" r="8" fill="#F4CFD3"/><circle cx="70" cy="105" r="8" fill="#F4CFD3"/>
        <circle cx="185" cy="30" r="8" fill="#F4CFD3"/><circle cx="190" cy="105" r="8" fill="#F4CFD3"/>
        <text x="115" y="122" font-size="9" text-anchor="middle" fill="#F4CFD3" font-weight="600">Giant Blob (69.7% Tangled)</text>
      </svg>
    </div>

    <div class="ba-divider" id="baDivider"><div class="ba-handle">&#8596;</div></div>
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

// Before/After draggable slider logic with smooth damped interpolation
const baWrap = document.getElementById('baWrap');
const baBefore = document.getElementById('baBefore');
const baDivider = document.getElementById('baDivider');
let dragging = false, targetSplit = 50, currentSplit = 50, splitRaf = null;
function applySplit(pct) {
  baBefore.style.clipPath = `inset(0 ${(100 - pct).toFixed(2)}% 0 0)`;
  baDivider.style.left = pct.toFixed(2) + '%';
}
function tickSplit() {
  const diff = targetSplit - currentSplit;
  if (Math.abs(diff) < 0.05) {
    currentSplit = targetSplit;
    applySplit(currentSplit);
    splitRaf = null;
    return;
  }
  currentSplit += diff * 0.24;
  applySplit(currentSplit);
  splitRaf = requestAnimationFrame(tickSplit);
}
function setSplit(pct) {
  targetSplit = Math.max(5, Math.min(95, pct));
  if (!splitRaf) splitRaf = requestAnimationFrame(tickSplit);
}
baWrap.addEventListener('pointerdown', (e) => {
  dragging = true;
  if (baWrap.setPointerCapture) try { baWrap.setPointerCapture(e.pointerId); } catch (_) {}
  updateFromClientX(e.clientX);
});
window.addEventListener('pointerup', () => { dragging = false; });
baWrap.addEventListener('pointermove', (e) => {
  if (dragging || e.buttons === 1) updateFromClientX(e.clientX);
});
baWrap.addEventListener('touchmove', (e) => {
  if (e.touches[0]) updateFromClientX(e.touches[0].clientX);
}, {passive: true});
function updateFromClientX(cx) {
  const r = baWrap.getBoundingClientRect();
  setSplit(((cx - r.left) / Math.max(1, r.width)) * 100);
}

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
  x: Math.random() * 1000, y: Math.random() * 540,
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


EXPLODED_PIPELINE_HTML = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;500;600&display=swap');
* { box-sizing: border-box; }
body { margin: 0; background: transparent; font-family: 'Inter', system-ui, sans-serif; overflow: visible; }
.stage {
  position: relative;
  height: 460px;
  background: transparent;
  padding: 4px 8px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.canvas-area {
  position: relative;
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 4px 0;
}
.layer {
  position: absolute;
  width: min(310px, 86vw);
  min-height: 46px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 14px;
  font-size: 12.5px;
  font-weight: 600;
  color: #1F171A;
  box-shadow: 0 14px 28px rgba(53, 8, 23, 0.14);
  will-change: transform;
  transition: box-shadow 0.45s ease;
}
.layer code {
  font-size: 10.5px;
  background: rgba(255, 255, 255, 0.72);
  padding: 3px 8px;
  border-radius: 999px;
  white-space: nowrap;
}
.callout {
  position: absolute;
  width: 215px;
  font-size: 11.5px;
  line-height: 1.35;
  color: #3D3135;
  background: rgba(255, 253, 249, 0.90);
  border-left: 3px solid #C88A2E;
  border-radius: 10px;
  padding: 6px 10px;
  pointer-events: none;
  box-shadow: 0 8px 20px rgba(53, 8, 23, 0.08);
  will-change: transform, opacity;
}
.callout strong { color: #5A122B; }
@media (max-width: 780px) {
  .callout { display: none; }
  .layer { font-size: 11.5px; padding: 7px 11px; }
}
</style>
</head>
<body>
<div class="stage" id="stage">
  <div class="canvas-area" id="area"></div>
</div>
<script>
const layers = [
  { name: '1. Artificial Urgency', mod: '24-Hour Pressure', bg: '#F4CFD3', side: 'left', desc: 'Flags "urgent departure" and "limited seats" hooks.' },
  { name: '2. Masked Contacts', mod: 'Phone & WhatsApp', bg: '#DCF2CD', side: 'right', desc: 'Reads flyer numbers and de-obfuscates hidden digits.' },
  { name: '3. Payment Clues', mod: 'Wallet & IBAN', bg: '#CFE8F7', side: 'left', desc: 'Extracts EasyPaisa, JazzCash, and bank account links.' },
  { name: '4. Visa Traps', mod: 'Done Base / Dunki', bg: '#F3EBC9', side: 'right', desc: 'Spots "no interview, no IELTS" and smuggling terms.' },
  { name: '5. Promoter Check', mod: 'BEOE Registry', bg: '#D3CCF6', side: 'left', desc: 'Checks claimed OEP licence numbers and agency names.' },
  { name: '6. Network Links', mod: 'Shared Pattern', bg: '#F5D9CD', side: 'right', desc: 'Groups connected ads while filtering out generic hubs.' },
];

const area = document.getElementById('area');

const layerEls = layers.map((l, idx) => {
  const el = document.createElement('div');
  el.className = 'layer';
  el.style.background = l.bg;
  el.style.zIndex = 20 - idx;
  el.innerHTML = `<span>${l.name}</span><code>${l.mod}</code>`;
  area.appendChild(el);

  const note = document.createElement('div');
  note.className = 'callout';
  note.innerHTML = `<strong>${l.mod}</strong><br>${l.desc}`;
  area.appendChild(note);
  return { el, note, l, idx };
});

let targetProgress = 0;
let currentProgress = 0;
let animId = null;

function easeInOutQuad(t) {
  return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
}

function renderProgress(progress) {
  const base = Math.max(0, Math.min(1, progress));
  const vw = area.clientWidth || window.innerWidth || 900;
  const mobile = vw < 780;
  const centerOffset = (layers.length - 1) / 2;

  layerEls.forEach(({ el, note, l, idx }) => {
    const stagger = idx * 0.04;
    const localRaw = Math.max(0, Math.min(1, (base - stagger) / (1 - stagger)));
    const explode = easeInOutQuad(localRaw);
    const rel = idx - centerOffset;
    const spreadY = rel * (7 + explode * (mobile ? 56 : 52));
    const shiftX = mobile ? 0 : explode * (l.side === 'left' ? -105 : 105);
    const rot = mobile ? 0 : explode * (l.side === 'left' ? -2.8 : 2.8);
    el.style.transform = `translate3d(${shiftX.toFixed(2)}px, ${spreadY.toFixed(2)}px, 0) rotate(${rot.toFixed(2)}deg) scale(${(1 - (1 - explode) * idx * 0.012).toFixed(4)})`;

    if (!mobile) {
      const noteX = (l.side === 'left' ? -1 : 1) * Math.min(388, Math.max(290, vw * 0.365));
      note.style.opacity = Math.max(0, (explode - 0.16) / 0.84).toFixed(3);
      note.style.transform = `translate3d(${noteX.toFixed(2)}px, ${spreadY.toFixed(2)}px, 0)`;
    }
  });
}

function stepAnimation() {
  const diff = targetProgress - currentProgress;
  if (Math.abs(diff) < 0.0006) {
    currentProgress = targetProgress;
    renderProgress(currentProgress);
    animId = null;
    return;
  }
  // Smooth damped glide for both scroll-down breakdown and scroll-up rejoin
  currentProgress += diff * 0.075;
  renderProgress(currentProgress);
  animId = requestAnimationFrame(stepAnimation);
}

function kickAnimation(nextTarget) {
  if (Math.abs(nextTarget - targetProgress) > 0.0006) {
    targetProgress = nextTarget;
    if (!animId) {
      animId = requestAnimationFrame(stepAnimation);
    }
  }
}

function bindParentScroll() {
  let win = window, doc = document;
  try { win = window.parent; doc = window.parent.document; } catch (e) {}
  let baselineTop = null;

  const getMaxScrollTop = () => {
    let maxTop = win.scrollY || (doc.documentElement && doc.documentElement.scrollTop) || (doc.body && doc.body.scrollTop) || 0;
    let cur = window.frameElement;
    while (cur) {
      if (cur.scrollTop && cur.scrollTop > maxTop) maxTop = cur.scrollTop;
      cur = cur.parentElement;
    }
    return maxTop;
  };

  const onScroll = () => {
    const iframeEl = window.frameElement;
    if (!iframeEl) return;
    const rect = iframeEl.getBoundingClientRect();
    const vh = win.innerHeight || (doc.documentElement && doc.documentElement.clientHeight) || 800;
    const maxTop = getMaxScrollTop();
    if (baselineTop === null || (maxTop === 0 && rect.top > 120)) {
      baselineTop = rect.top;
    } else if (rect.top > baselineTop) {
      baselineTop = rect.top;
    }
    const scrolled = Math.max(0, baselineTop - rect.top, maxTop > 0 ? maxTop * 0.9 : 0);
    const travel = Math.max(240, Math.min(360, vh * 0.40));
    kickAnimation(Math.max(0, Math.min(1, scrolled / travel)));
  };

  doc.addEventListener('scroll', onScroll, {passive: true, capture: true});
  win.addEventListener('scroll', onScroll, {passive: true});
  win.addEventListener('resize', () => { renderProgress(currentProgress); onScroll(); }, {passive: true});
  let el = window.frameElement;
  while (el) {
    el.addEventListener('scroll', onScroll, {passive: true});
    el = el.parentElement;
  }
  onScroll();
  // Recalibrate once Streamlit finishes initial hero/CSS layout
  setTimeout(onScroll, 250);
}

renderProgress(0);
bindParentScroll();
</script>
</body>
</html>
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


def render_scam_indicator_html(scam_indicator: dict[str, Any]) -> str:
    """Render a dedicated Scam Indicator card based on deception cues."""
    level = scam_indicator.get("level", "LOW")
    label = html.escape(scam_indicator.get("label", "Low Scam Signals"))
    reasons = scam_indicator.get("reasons", [])
    if level == "LIKELY_SCAM":
        bg, fg, border = "#F4CFD3", "#5A122B", "#B4233C"
    elif level == "POSSIBLE_SCAM":
        bg, fg, border = "#F3EBC9", "#614308", "#C88A2E"
    else:
        bg, fg, border = "#DCF2CD", "#1E4612", "#6FA953"
    tags = "".join(
        f'<span style="display:inline-block;background:rgba(255,255,255,0.72);color:{fg};'
        f'padding:2px 8px;border-radius:999px;font-size:0.74rem;font-weight:600;margin:2px 4px 2px 0">'
        f'{html.escape(r)}</span>'
        for r in reasons
    ) or f'<span style="font-size:0.78rem;color:{fg}">No deception patterns detected</span>'
    return (
        f'<div style="background:{bg};border:1.5px solid {border};border-radius:16px;'
        f'padding:12px 14px;margin-top:10px">'
        f'<div style="font-size:0.72rem;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:{fg}">'
        f'Scam Indicator</div>'
        f'<div style="font-family:Cormorant Garamond,Georgia,serif;font-size:1.45rem;font-weight:700;color:{fg};margin:2px 0 6px 0">'
        f'{label}</div>'
        f'<div>{tags}</div></div>'
    )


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
    """Render a spacious, zoomable bipartite node-link graph for a candidate operation."""
    ad_nodes = sorted({f"ad:{aid}" for aid in group.get("ad_ids", [])})[:16]
    sel_nodes = sorted(set(group.get("selectors", [])))[:16]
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
    for e in (cut_edges or [])[:12]:
        if e["ad_node"] in allowed:
            if e["target_node"] not in sel_nodes:
                sel_nodes.append(e["target_node"])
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
body {{ margin:0; font-family:Inter,system-ui,sans-serif; background:#240612; color:#FAF7F2; border-radius:22px; overflow:hidden; }}
#wrap {{ position:relative; width:100%; height:520px; background:radial-gradient(circle at 50% 40%, #4A0E24 0%, #240612 100%); }}
canvas {{ width:100%; height:100%; display:block; cursor:grab; }}
canvas:active {{ cursor:grabbing; }}
#legend {{ position:absolute; top:12px; left:14px; font-size:11.5px; color:rgba(250,247,242,0.88); background:rgba(0,0,0,0.34); padding:6px 12px; border-radius:999px; backdrop-filter:blur(6px); }}
#zoombar {{ position:absolute; top:12px; right:14px; display:flex; gap:6px; }}
.zbtn {{ background:rgba(250,247,242,0.16); color:#FAF7F2; border:1px solid rgba(250,247,242,0.28); border-radius:999px; padding:4px 11px; font-size:12px; font-weight:600; cursor:pointer; }}
.zbtn:hover {{ background:rgba(247,208,138,0.28); }}
#tip {{ position:absolute; bottom:12px; left:14px; right:14px; max-width:max-content; font-size:12px; color:#F7D08A; background:rgba(0,0,0,0.42); padding:6px 14px; border-radius:999px; }}
</style></head><body>
<div id="wrap">
  <canvas id="g"></canvas>
  <div id="legend">&#9679; Cream: Ads &nbsp;|&nbsp; &#9679; Gold/Pastel: Selectors &amp; pHash &nbsp;|&nbsp; Dashed Red: Guard-Cut Bridge</div>
  <div id="zoombar">
    <button class="zbtn" id="zin">+</button>
    <button class="zbtn" id="zout">&minus;</button>
    <button class="zbtn" id="zreset">Reset</button>
  </div>
  <div id="tip">Hover or drag any node &middot; Use + / &minus; to zoom</div>
</div>
<script>
const data = {payload};
const canvas = document.getElementById('g');
const tip = document.getElementById('tip');
const ctx = canvas.getContext('2d');
let W = 0, H = 0, scale = 1.0, panX = 0, panY = 0;

function colorFor(id, type) {{
  if (type === 'ad') return '#FAF7F2';
  const k = id.split(':')[0];
  return ({{phone:'#F4CFD3', whatsapp:'#DCF2CD', wallet:'#F3EBC9', iban:'#D3CCF6', email:'#CFE8F7', phash:'#F7D08A'}})[k] || '#F7D08A';
}}

const nodes = [];
const byId = {{}};
function layoutNodes() {{
  W = canvas.width = canvas.clientWidth;
  H = canvas.height = canvas.clientHeight;
  const padY = 64, usableH = Math.max(200, H - padY * 2);
  const mobile = W < 620;
  const leftX = mobile ? W * 0.28 : W * 0.30;
  const rightX = mobile ? W * 0.72 : W * 0.68;

  const adStep = usableH / Math.max(1, data.ads.length);
  data.ads.forEach((id, i) => {{
    const y = padY + (i + 0.5) * adStep;
    const x = leftX + (i % 2 === 0 ? -10 : 10);
    if (!byId[id]) {{
      const n = {{id, label: id.replace('ad:', ''), type:'ad', x, y}};
      nodes.push(n); byId[id] = n;
    }} else if (!byId[id].pinned) {{
      byId[id].x = x; byId[id].y = y;
    }}
  }});

  const selStep = usableH / Math.max(1, data.selectors.length);
  data.selectors.forEach((id, i) => {{
    const y = padY + (i + 0.5) * selStep;
    const x = rightX + (i % 2 === 0 ? -10 : 10);
    if (!byId[id]) {{
      const n = {{id, label: id.length > 28 ? id.slice(0, 26) + '..' : id, type:'sel', x, y}};
      nodes.push(n); byId[id] = n;
    }} else if (!byId[id].pinned) {{
      byId[id].x = x; byId[id].y = y;
    }}
  }});
}}
layoutNodes();
window.addEventListener('resize', layoutNodes);

document.getElementById('zin').onclick = () => {{ scale = Math.min(2.2, scale + 0.2); }};
document.getElementById('zout').onclick = () => {{ scale = Math.max(0.6, scale - 0.2); }};
document.getElementById('zreset').onclick = () => {{ scale = 1.0; panX = 0; panY = 0; nodes.forEach(n => n.pinned = false); layoutNodes(); }};

let hover = null, dragNode = null, panning = false, lastX = 0, lastY = 0;
let mx = 0, my = 0, smx = 0, smy = 0, inCanvas = false, darkAlpha = 0;
function toWorld(cx, cy) {{
  return {{ x: (cx - W/2 - panX) / scale + W/2, y: (cy - H/2 - panY) / scale + H/2 }};
}}

canvas.addEventListener('mouseenter', (e) => {{
  const r = canvas.getBoundingClientRect();
  mx = smx = e.clientX - r.left; my = smy = e.clientY - r.top;
  inCanvas = true;
}});
canvas.addEventListener('mouseleave', () => {{ inCanvas = false; hover = null; }});

canvas.addEventListener('mousedown', (e) => {{
  const r = canvas.getBoundingClientRect();
  const pt = toWorld(e.clientX - r.left, e.clientY - r.top);
  dragNode = nodes.find(n => Math.hypot(n.x - pt.x, n.y - pt.y) < 18) || null;
  if (!dragNode) panning = true;
  lastX = e.clientX; lastY = e.clientY;
}});
window.addEventListener('mouseup', () => {{ dragNode = null; panning = false; }});
canvas.addEventListener('mousemove', (e) => {{
  const r = canvas.getBoundingClientRect();
  mx = e.clientX - r.left; my = e.clientY - r.top;
  inCanvas = true;
  if (dragNode) {{
    const pt = toWorld(mx, my);
    dragNode.x = pt.x; dragNode.y = pt.y; dragNode.pinned = true;
    return;
  }}
  if (panning) {{
    panX += e.clientX - lastX; panY += e.clientY - lastY;
    lastX = e.clientX; lastY = e.clientY;
    return;
  }}
  const pt = toWorld(mx, my);
  hover = nodes.find(n => Math.hypot(n.x - pt.x, n.y - pt.y) < 18) || null;
  if (hover) {{
    const rel = data.edges.filter(ed => ed.source === hover.id || ed.target === hover.id);
    const reasons = [...new Set(rel.map(ed => ed.reason))].slice(0, 2).join(' · ');
    tip.textContent = (hover.type === 'ad' ? 'Ad ' : 'Clue ') + hover.id + (reasons ? ' — ' + reasons : '');
  }} else {{
    tip.textContent = 'Hover or drag any node · Use + / − to zoom';
  }}
}});

function draw() {{
  ctx.clearRect(0, 0, W, H);
  ctx.save();
  ctx.translate(W/2 + panX, H/2 + panY);
  ctx.scale(scale, scale);
  ctx.translate(-W/2, -H/2);

  for (const e of data.edges) {{
    const s = byId[e.source], t = byId[e.target];
    if (!s || !t) continue;
    const hi = hover && (hover.id === s.id || hover.id === t.id);
    ctx.save();
    if (!e.active) ctx.setLineDash([6, 6]);
    ctx.strokeStyle = !e.active ? 'rgba(244, 102, 114, 0.72)' : (hi ? '#F7D08A' : 'rgba(250, 247, 242, 0.28)');
    ctx.lineWidth = hi ? 2.6 : 1.4;
    const mx = (s.x + t.x) / 2;
    ctx.beginPath();
    ctx.moveTo(s.x, s.y);
    ctx.bezierCurveTo(mx, s.y, mx, t.y, t.x, t.y);
    ctx.stroke();
    ctx.restore();
  }}

  for (const n of nodes) {{
    const hi = hover && hover.id === n.id;
    ctx.fillStyle = colorFor(n.id, n.type);
    ctx.beginPath();
    ctx.arc(n.x, n.y, hi ? 11 : 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = 'rgba(36, 6, 18, 0.55)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = hi ? '#F7D08A' : 'rgba(250, 247, 242, 0.92)';
    ctx.font = (hi ? '600 ' : '500 ') + '12px Inter, sans-serif';
    if (n.type === 'ad') {{
      ctx.textAlign = 'right';
      ctx.fillText(n.label, n.x - 14, n.y + 4);
    }} else {{
      ctx.textAlign = 'left';
      ctx.fillText(n.label, n.x + 14, n.y + 4);
    }}
  }}
  ctx.restore();

  // Subtle dimming + warm torchlight beam following the pointer inside the graph area
  darkAlpha += ((inCanvas ? 0.48 : 0.0) - darkAlpha) * 0.12;
  smx += (mx - smx) * 0.22;
  smy += (my - smy) * 0.22;
  if (darkAlpha > 0.01) {{
    const beam = ctx.createRadialGradient(smx, smy, 42, smx, smy, 215);
    beam.addColorStop(0, 'rgba(10, 2, 5, 0)');
    beam.addColorStop(0.55, `rgba(10, 2, 5, ${{(darkAlpha * 0.52).toFixed(3)}})`);
    beam.addColorStop(1, `rgba(10, 2, 5, ${{darkAlpha.toFixed(3)}})`);
    ctx.fillStyle = beam;
    ctx.fillRect(0, 0, W, H);

    const warm = ctx.createRadialGradient(smx, smy, 2, smx, smy, 130);
    warm.addColorStop(0, `rgba(247, 208, 138, ${{(darkAlpha * 0.30).toFixed(3)}})`);
    warm.addColorStop(1, 'rgba(247, 208, 138, 0)');
    ctx.fillStyle = warm;
    ctx.fillRect(0, 0, W, H);
  }}

  requestAnimationFrame(draw);
}}
draw();
</script></body></html>"""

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
  height: 540px;
  border-radius: 26px;
  background: radial-gradient(circle at 50% 25%, #751D3D 0%, #4A0E24 52%, #240612 100%);
  color: #FAF7F2;
  overflow: hidden;
  padding: 20px 26px 14px 26px;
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
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11.5px;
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
  font-size: 38px;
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
  width: min(860px, 100%);
  height: 186px;
  margin: 6px auto 4px auto;
  border-radius: 20px;
  overflow: hidden;
  border: 1px solid rgba(250, 247, 242, 0.24);
  box-shadow: 0 14px 32px rgba(12, 2, 6, 0.42);
  cursor: ew-resize;
  user-select: none;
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
    <span>JobTrap Trace &middot; Drag Slider to Compare Before &amp; After</span>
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
          Normalized: <strong>+923035024577</strong> &middot; Scheme: <strong>done_base_visa (77%)</strong><br>
          Blob Guard: <strong>69.7% &rarr; 6.5%</strong> largest share &middot; Precision <strong>1.00</strong>
        </div>
        <div class="ba-chips">
          <span class="ba-chip chip-bad">Risk 85 / 100</span>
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

// Before/After draggable slider logic
const baWrap = document.getElementById('baWrap');
const baBefore = document.getElementById('baBefore');
const baDivider = document.getElementById('baDivider');
let dragging = false;
function setSplit(pct) {
  const clamped = Math.max(5, Math.min(95, pct));
  baBefore.style.clipPath = `inset(0 ${100 - clamped}% 0 0)`;
  baDivider.style.left = clamped + '%';
}
baWrap.addEventListener('mousedown', (e) => { dragging = true; updateFromEvent(e); });
window.addEventListener('mouseup', () => { dragging = false; });
baWrap.addEventListener('mousemove', (e) => { if (dragging || e.buttons === 1) updateFromEvent(e); });
baWrap.addEventListener('touchmove', (e) => {
  if (e.touches[0]) updateFromClientX(e.touches[0].clientX);
}, {passive: true});
function updateFromEvent(e) { updateFromClientX(e.clientX); }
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
body { margin: 0; background: transparent; font-family: 'Inter', system-ui, sans-serif; overflow: hidden; }
.stage {
  position: relative;
  height: 410px;
  border-radius: 24px;
  background: linear-gradient(135deg, #FFFDF9 0%, #F5EEE5 100%);
  border: 2px solid transparent;
  background-image:
    linear-gradient(135deg, #FFFDF9 0%, #F5EEE5 100%),
    linear-gradient(120deg, #F4CFD3, #C88A2E, #CFE8F7, #D3CCF6);
  background-origin: border-box;
  background-clip: padding-box, border-box;
  padding: 18px 24px;
  box-shadow: 0 12px 28px rgba(53, 8, 23, 0.08);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.head h2 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 26px;
  margin: 0;
  color: #350817;
}
.phase-pill {
  font-size: 11.5px;
  font-weight: 600;
  padding: 5px 14px;
  border-radius: 999px;
  background: #5A122B;
  color: #FAF7F2;
  transition: background 0.3s ease;
}
.canvas-area {
  position: relative;
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 6px 0;
}
.layer {
  position: absolute;
  width: 290px;
  height: 46px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  font-size: 12.5px;
  font-weight: 600;
  color: #1F171A;
  box-shadow: 0 10px 22px rgba(53, 8, 23, 0.14);
  border: 1px solid rgba(31, 23, 26, 0.12);
  transition: transform 0.12s linear, box-shadow 0.2s ease;
}
.layer code {
  font-size: 11px;
  background: rgba(255, 255, 255, 0.65);
  padding: 2px 7px;
  border-radius: 999px;
}
.callout {
  position: absolute;
  width: 230px;
  font-size: 11.5px;
  line-height: 1.35;
  color: #463A3F;
  background: rgba(255, 255, 255, 0.92);
  border: 1px dashed rgba(90, 18, 43, 0.32);
  border-radius: 12px;
  padding: 6px 10px;
  pointer-events: none;
  transition: opacity 0.15s linear, transform 0.15s linear;
}
.callout strong { color: #5A122B; }
.controls {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
  color: #463A3F;
}
input[type=range] {
  flex: 1;
  accent-color: #5A122B;
  cursor: pointer;
}
</style>
</head>
<body>
<div class="stage" id="stage">
  <div class="head">
    <h2>Exploded Architecture &mdash; Scroll to Break Apart &amp; Reassemble</h2>
    <span class="phase-pill" id="phasePill">Assembled Stack (0%)</span>
  </div>
  <div class="canvas-area" id="area"></div>
  <div class="controls">
    <span>Assembled</span>
    <input type="range" id="scrub" min="0" max="100" value="0">
    <span>Exploded</span>
    <span>Sealed Case</span>
  </div>
</div>
<script>
const layers = [
  { name: '1. Collector & SHA-256', mod: 'snapshot.py', bg: '#F4CFD3', side: 'left', desc: 'Hashes raw ad text or flyer bytes before any parsing.' },
  { name: '2. OCR & Selector Extract', mod: 'ocr.py + extractors.py', bg: '#DCF2CD', side: 'right', desc: 'Reads Urdu/English flyers & pulls phones, wallets, IBANs.' },
  { name: '3. Red-Flag & Scheme Engine', mod: 'rules.py + schemes.py', bg: '#CFE8F7', side: 'left', desc: 'Scores 10 deception cues & classifies done-base / dunki.' },
  { name: '4. BEOE OEP Registry', mod: 'beoe.py', bg: '#F3EBC9', side: 'right', desc: 'Verifies claimed licence numbers & promoter names.' },
  { name: '5. Graph & Giant-Blob Guard', mod: 'graph.py + blob_guard.py', bg: '#D3CCF6', side: 'left', desc: 'Clusters operations & cuts aggregator/stock-flyer bridges.' },
  { name: '6. Human Audit & STIX 2.1', mod: 'review.py + case_file.py', bg: '#F5D9CD', side: 'right', desc: 'Blurred review, human sign-off & HTML / JSON / STIX bundle.' },
];

const area = document.getElementById('area');
const scrub = document.getElementById('scrub');
const phasePill = document.getElementById('phasePill');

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

function renderProgress(pct) {
  const explode = pct <= 50 ? (pct / 50) : (1 - (pct - 50) / 50);
  if (pct < 15) {
    phasePill.textContent = 'Assembled Engine · Scroll Down to Explode';
    phasePill.style.background = '#5A122B';
  } else if (pct <= 78) {
    phasePill.textContent = `Exploded Components (${Math.round(explode * 100)}% Apart)`;
    phasePill.style.background = '#C88A2E';
  } else {
    phasePill.textContent = 'Reassembled · Sealed Case File Ready';
    phasePill.style.background = '#1E4612';
  }

  const centerOffset = (layers.length - 1) / 2;
  layerEls.forEach(({ el, note, l, idx }) => {
    const rel = idx - centerOffset;
    const spreadY = rel * (7 + explode * 39);
    const shiftX = explode * (l.side === 'left' ? -72 : 72);
    const rot = explode * (l.side === 'left' ? -2.2 : 2.2);
    el.style.transform = `translate(${shiftX}px, ${spreadY}px) rotate(${rot}deg) scale(${1 - (1 - explode) * idx * 0.012})`;

    const noteX = l.side === 'left' ? -295 : 295;
    note.style.opacity = Math.max(0, (explode - 0.18) / 0.82).toFixed(2);
    note.style.transform = `translate(${noteX}px, ${spreadY}px)`;
  });
}

scrub.addEventListener('input', () => renderProgress(parseFloat(scrub.value)));

function bindParentScroll() {
  let win = window, doc = document;
  try { win = window.parent; doc = window.parent.document; } catch (e) {}
  const scrollTarget = doc.querySelector('[data-testid="stAppViewContainer"]') || doc.documentElement;
  const onScroll = () => {
    const iframeEl = window.frameElement;
    if (!iframeEl) return;
    const rect = iframeEl.getBoundingClientRect();
    const vh = win.innerHeight || 800;
    const raw = ((vh * 0.82 - rect.top) / (vh * 0.95)) * 100;
    const clamped = Math.max(0, Math.min(100, raw));
    scrub.value = String(Math.round(clamped));
    renderProgress(clamped);
  };
  scrollTarget.addEventListener('scroll', onScroll, {passive: true});
  win.addEventListener('scroll', onScroll, {passive: true});
  onScroll();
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

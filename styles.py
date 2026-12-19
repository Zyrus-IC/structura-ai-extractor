"""Light pastel glassmorphism CSS theme and custom UI HTML components for Structura."""

from __future__ import annotations

import html
import json


THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --bg-peach: #ffe8dc;
  --bg-lavender: #ebe3ff;
  --bg-mint: #dbf9ec;
  --glass-bg: rgba(255, 255, 255, 0.62);
  --glass-bg-strong: rgba(255, 255, 255, 0.78);
  --glass-border: rgba(255, 255, 255, 0.90);
  --glass-shadow: 0 18px 45px rgba(98, 86, 132, 0.10), 0 2px 10px rgba(98, 86, 132, 0.05);
  --glass-shadow-hover: 0 24px 52px rgba(98, 86, 132, 0.16), 0 4px 14px rgba(98, 86, 132, 0.08);
  --text-main: #221f30;
  --text-muted: #5d5873;
  --text-soft: #7f7a96;
  --accent-peach: #f4978e;
  --accent-lavender: #8b5cf6;
  --accent-mint: #10b981;
  --accent-amber: #f59e0b;
  --accent-rose: #f43f5e;
  --radius-card: 24px;
  --radius-pill: 999px;
}

/* Global typography & pastel animated mesh background */
html, body, [class*="css"], .stApp {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
  color: var(--text-main) !important;
}

.stApp {
  background:
    radial-gradient(at 10% 15%, rgba(255, 214, 194, 0.92) 0px, transparent 48%),
    radial-gradient(at 88% 12%, rgba(223, 211, 255, 0.92) 0px, transparent 46%),
    radial-gradient(at 78% 88%, rgba(203, 245, 227, 0.90) 0px, transparent 50%),
    radial-gradient(at 18% 84%, rgba(255, 228, 240, 0.85) 0px, transparent 48%),
    linear-gradient(135deg, #fff5f0 0%, #f5f1ff 50%, #effcf6 100%) !important;
  background-attachment: fixed !important;
  overflow-x: hidden;
}

/* Hide Streamlit chrome (header, footer, deploy toolbar, menu) */
header[data-testid="stHeader"],
footer,
#MainMenu,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"] {
  display: none !important;
  visibility: hidden !important;
}

/* Remove extra top padding */
.block-container {
  padding-top: 1.4rem !important;
  padding-bottom: 2.2rem !important;
  padding-left: 2rem !important;
  padding-right: 2rem !important;
  max-width: 1480px !important;
}

/* Floating ambient pastel blobs */
.structura-blobs {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
}

.structura-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(68px);
  opacity: 0.58;
  animation: floatBlob 18s ease-in-out infinite alternate;
}

.blob-1 {
  width: 380px;
  height: 380px;
  background: #ffd1be;
  top: -80px;
  left: -90px;
  animation-duration: 16s;
}

.blob-2 {
  width: 420px;
  height: 420px;
  background: #d8cbff;
  top: 6%;
  right: -110px;
  animation-duration: 21s;
  animation-delay: -5s;
}

.blob-3 {
  width: 360px;
  height: 360px;
  background: #baf0da;
  bottom: -90px;
  left: 34%;
  animation-duration: 24s;
  animation-delay: -9s;
}

@keyframes floatBlob {
  0% { transform: translate(0px, 0px) scale(1); }
  50% { transform: translate(26px, -22px) scale(1.06); }
  100% { transform: translate(-18px, 18px) scale(0.96); }
}

/* Keep Streamlit content above blobs */
.stApp > div {
  position: relative;
  z-index: 1;
}

/* Custom sleek pastel scrollbar */
::-webkit-scrollbar {
  width: 9px;
  height: 9px;
}
::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.35);
  border-radius: 999px;
}
::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, rgba(244, 151, 142, 0.65), rgba(167, 139, 250, 0.65));
  border-radius: 999px;
  border: 2px solid rgba(255, 255, 255, 0.5);
}
::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(180deg, #f4978e, #8b5cf6);
}

/* Hero Banner */
.hero-glass {
  background: var(--glass-bg);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-card);
  box-shadow: var(--glass-shadow);
  padding: 1.25rem 1.7rem;
  margin-bottom: 1.15rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 1rem;
  transition: transform 0.35s ease, box-shadow 0.35s ease;
}

.hero-glass:hover {
  box-shadow: var(--glass-shadow-hover);
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 0.9rem;
}

.brand-mark {
  width: 48px;
  height: 48px;
  border-radius: 16px;
  background: linear-gradient(135deg, #f4978e 0%, #a78bfa 55%, #34d399 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.45rem;
  color: #fff;
  box-shadow: 0 10px 24px rgba(139, 92, 246, 0.28);
  flex-shrink: 0;
}

.hero-title {
  font-size: 1.95rem !important;
  font-weight: 800 !important;
  line-height: 1.12 !important;
  letter-spacing: -0.03em !important;
  margin: 0 !important;
  background: linear-gradient(90deg, #e76f6a, #7c3aed, #059669, #e76f6a);
  background-size: 260% auto;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: gradientFlow 7s linear infinite;
}

@keyframes gradientFlow {
  0% { background-position: 0% center; }
  100% { background-position: 260% center; }
}

.hero-subtitle {
  margin: 0.22rem 0 0 0;
  font-size: 0.90rem;
  color: var(--text-muted);
  font-weight: 500;
}

.status-pills {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.pill {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.38rem 0.85rem;
  border-radius: var(--radius-pill);
  font-size: 0.76rem;
  font-weight: 600;
  background: rgba(255, 255, 255, 0.74);
  border: 1px solid rgba(255, 255, 255, 0.95);
  box-shadow: 0 4px 12px rgba(98, 86, 132, 0.06);
  color: var(--text-main);
}

.pill-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}
.dot-green { background: #10b981; box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18); }
.dot-gray  { background: #cbd5e1; }
.dot-purple { background: #8b5cf6; box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.18); }

/* Frosted Bento Containers (Streamlit bordered containers) */
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--glass-bg) !important;
  backdrop-filter: blur(22px) !important;
  -webkit-backdrop-filter: blur(22px) !important;
  border: 1px solid var(--glass-border) !important;
  border-radius: var(--radius-card) !important;
  box-shadow: var(--glass-shadow) !important;
  padding: 1.05rem 1.15rem !important;
  transition: transform 0.28s cubic-bezier(.22,1,.36,1), box-shadow 0.28s ease !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  box-shadow: var(--glass-shadow-hover) !important;
}

/* Section headers inside bento cards */
.panel-kicker {
  font-size: 0.70rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.09em;
  color: var(--accent-lavender);
  margin-bottom: 0.15rem;
}

.panel-heading {
  font-size: 1.08rem;
  font-weight: 700;
  color: var(--text-main);
  margin: 0 0 0.65rem 0;
  letter-spacing: -0.015em;
}

/* Template selector buttons styled as tiltable frosted cards */
div[data-testid="stButton"] > button {
  border-radius: 16px !important;
  border: 1px solid rgba(255, 255, 255, 0.9) !important;
  background: rgba(255, 255, 255, 0.68) !important;
  color: var(--text-main) !important;
  font-weight: 600 !important;
  font-size: 0.85rem !important;
  padding: 0.62rem 0.9rem !important;
  box-shadow: 0 6px 16px rgba(98, 86, 132, 0.06) !important;
  transition: transform 0.22s cubic-bezier(.22,1,.36,1), box-shadow 0.22s ease, background 0.22s ease, border-color 0.22s ease !important;
}

div[data-testid="stButton"] > button:hover {
  transform: translateY(-3px) rotate(-0.35deg) !important;
  background: rgba(255, 255, 255, 0.92) !important;
  border-color: rgba(167, 139, 250, 0.55) !important;
  box-shadow: 0 12px 24px rgba(139, 92, 246, 0.14) !important;
}

/* Primary glowing Extract CTA button */
div[data-testid="stButton"] > button[kind="primary"] {
  background: linear-gradient(135deg, #f4978e 0%, #8b5cf6 52%, #10b981 100%) !important;
  background-size: 180% auto !important;
  color: #ffffff !important;
  border: none !important;
  font-weight: 700 !important;
  font-size: 0.92rem !important;
  padding: 0.72rem 1.25rem !important;
  box-shadow: 0 10px 28px rgba(139, 92, 246, 0.30), 0 0 0 0 rgba(167, 139, 250, 0.45) !important;
  transition: all 0.3s cubic-bezier(.22,1,.36,1) !important;
}

div[data-testid="stButton"] > button[kind="primary"]:hover {
  background-position: right center !important;
  transform: translateY(-3px) scale(1.01) !important;
  box-shadow: 0 14px 34px rgba(139, 92, 246, 0.42), 0 0 22px rgba(244, 151, 142, 0.45) !important;
}

/* Download button polish */
div[data-testid="stDownloadButton"] > button {
  border-radius: 14px !important;
  background: rgba(255, 255, 255, 0.85) !important;
  border: 1px solid rgba(16, 185, 129, 0.35) !important;
  color: #065f46 !important;
  font-weight: 700 !important;
  font-size: 0.83rem !important;
  padding: 0.52rem 0.95rem !important;
  box-shadow: 0 6px 14px rgba(16, 185, 129, 0.10) !important;
  transition: all 0.22s ease !important;
}

div[data-testid="stDownloadButton"] > button:hover {
  transform: translateY(-2px) !important;
  background: #ecfdf5 !important;
  border-color: rgba(16, 185, 129, 0.65) !important;
  box-shadow: 0 10px 20px rgba(16, 185, 129, 0.18) !important;
}

/* Text areas & inputs in glass style */
.stTextArea div[data-baseweb="textarea"],
.stTextArea div[data-baseweb="base-input"],
.stTextInput div[data-baseweb="input"],
.stTextInput div[data-baseweb="base-input"] {
  background: rgba(255, 255, 255, 0.88) !important;
  border-radius: 18px !important;
}

.stTextArea textarea, .stTextInput input, .stSelectbox [data-baseweb="select"] > div {
  background: rgba(255, 255, 255, 0.88) !important;
  border: 1px solid rgba(167, 139, 250, 0.28) !important;
  border-radius: 18px !important;
  color: var(--text-main) !important;
  font-size: 0.88rem !important;
  line-height: 1.55 !important;
  box-shadow: inset 0 2px 6px rgba(98, 86, 132, 0.04) !important;
  transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}

div[data-testid="stAlert"] {
  background: rgba(255, 241, 242, 0.92) !important;
  border: 1px solid rgba(244, 63, 94, 0.32) !important;
  border-radius: 16px !important;
  color: #881337 !important;
}
div[data-testid="stAlert"] * {
  color: #881337 !important;
}

.stTextArea textarea:focus, .stTextInput input:focus {
  border-color: rgba(139, 92, 246, 0.68) !important;
  box-shadow: 0 0 0 3px rgba(167, 139, 250, 0.20) !important;
}

.stTextArea label, .stTextInput label, .stSelectbox label {
  color: var(--text-muted) !important;
  font-weight: 600 !important;
  font-size: 0.82rem !important;
}

/* Active template summary card */
.active-template-card {
  background: linear-gradient(135deg, rgba(255,255,255,0.88), rgba(247,242,255,0.82));
  border: 1px solid rgba(167, 139, 250, 0.35);
  border-radius: 18px;
  padding: 0.75rem 0.95rem;
  margin-bottom: 0.75rem;
  transition: transform 0.25s ease;
}

.active-template-card:hover {
  transform: translateY(-2px);
}

.field-chip {
  display: inline-block;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  font-weight: 500;
  color: #5b21b6;
  background: rgba(237, 233, 254, 0.85);
  border: 1px solid rgba(167, 139, 250, 0.32);
  padding: 0.18rem 0.54rem;
  border-radius: 999px;
  margin: 0.15rem 0.2rem 0.15rem 0;
}

/* Text stats strip */
.text-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.76rem;
  color: var(--text-soft);
  margin: -0.25rem 0 0.65rem 0;
  padding: 0 0.2rem;
}

/* Validation badges + CSS-only confetti burst check animation */
.badge-wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 0.75rem;
}

.val-badge {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.40rem 0.92rem;
  border-radius: 999px;
  font-size: 0.80rem;
  font-weight: 700;
  letter-spacing: 0.01em;
}

.val-valid {
  background: linear-gradient(135deg, #d1fae5, #a7f3d0);
  color: #065f46;
  border: 1px solid rgba(16, 185, 129, 0.45);
  box-shadow: 0 6px 18px rgba(16, 185, 129, 0.20);
}

.val-fixed {
  background: linear-gradient(135deg, #fef3c7, #fde68a);
  color: #92400e;
  border: 1px solid rgba(245, 158, 11, 0.45);
  box-shadow: 0 6px 18px rgba(245, 158, 11, 0.20);
}

.val-error {
  background: linear-gradient(135deg, #ffe4e6, #fecdd3);
  color: #9f1239;
  border: 1px solid rgba(244, 63, 94, 0.45);
}

/* Animated checkmark circle + subtle CSS confetti dots */
.check-pop {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #10b981;
  color: #fff;
  font-size: 0.72rem;
  font-weight: 800;
  animation: popIn 0.45s cubic-bezier(.17,.89,.32,1.49) forwards;
}

.check-pop::before,
.check-pop::after {
  content: "";
  position: absolute;
  inset: -2px;
  border-radius: 50%;
  pointer-events: none;
  opacity: 0;
}

.check-pop::before {
  box-shadow:
    -14px -10px 0 -7px #f4978e,
     14px -12px 0 -7px #a78bfa,
    -16px   8px 0 -7px #fbbf24,
     16px   8px 0 -7px #34d399,
      0px -17px 0 -7px #60a5fa;
  animation: confettiBurst 0.9s ease-out 0.12s forwards;
}

.check-pop::after {
  border: 2px solid #10b981;
  animation: ringPulse 0.8s ease-out forwards;
}

@keyframes popIn {
  0% { transform: scale(0.3) rotate(-25deg); opacity: 0; }
  100% { transform: scale(1) rotate(0deg); opacity: 1; }
}

@keyframes confettiBurst {
  0% { transform: scale(0.35); opacity: 1; }
  80% { transform: scale(1.25); opacity: 0.85; }
  100% { transform: scale(1.55); opacity: 0; }
}

@keyframes ringPulse {
  0% { transform: scale(0.9); opacity: 0.85; }
  100% { transform: scale(1.9); opacity: 0; }
}

/* Metrics chips row */
.metric-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.5rem;
  margin-bottom: 0.75rem;
}

.metric-chip {
  background: rgba(255, 255, 255, 0.74);
  border: 1px solid rgba(255, 255, 255, 0.95);
  border-radius: 14px;
  padding: 0.45rem 0.6rem;
  text-align: center;
}

.metric-val {
  font-size: 0.95rem;
  font-weight: 800;
  color: var(--text-main);
  line-height: 1.15;
}

.metric-lbl {
  font-size: 0.66rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--text-soft);
  margin-top: 0.1rem;
}

/* CSS-only loading shimmer skeleton */
.shimmer-box {
  background: rgba(255, 255, 255, 0.55);
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: 18px;
  padding: 1.1rem;
}

.shimmer-line {
  height: 13px;
  border-radius: 999px;
  margin-bottom: 0.68rem;
  background: linear-gradient(90deg, rgba(235,227,255,0.7) 25%, rgba(255,255,255,0.95) 50%, rgba(219,249,236,0.7) 75%);
  background-size: 200% 100%;
  animation: shimmerSlide 1.35s ease-in-out infinite;
}

@keyframes shimmerSlide {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* Empty output state card */
.empty-output {
  background: linear-gradient(135deg, rgba(255,255,255,0.52), rgba(245,241,255,0.55));
  border: 1.5px dashed rgba(167, 139, 250, 0.42);
  border-radius: 20px;
  padding: 2.8rem 1.4rem;
  text-align: center;
}

.empty-icon {
  font-size: 2.2rem;
  margin-bottom: 0.55rem;
}

.empty-title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--text-main);
  margin-bottom: 0.3rem;
}

.empty-desc {
  font-size: 0.84rem;
  color: var(--text-muted);
  max-width: 280px;
  margin: 0 auto;
  line-height: 1.5;
}

/* Expander styling */
details[data-testid="stExpander"] {
  background: rgba(255, 255, 255, 0.55) !important;
  border: 1px solid rgba(255, 255, 255, 0.88) !important;
  border-radius: 16px !important;
  margin-top: 0.6rem !important;
}

/* Compact dataframe */
div[data-testid="stDataFrame"] {
  border-radius: 14px !important;
  overflow: hidden !important;
}

/* Responsive tweak */
@media (max-width: 900px) {
  .metric-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .block-container {
    padding-left: 1rem !important;
    padding-right: 1rem !important;
  }
}
</style>
"""


def _highlight_json_html(json_str: str) -> str:
    """Convert a pretty-printed JSON string into pastel syntax-highlighted HTML."""
    import re

    escaped = html.escape(json_str)

    # Order matters: strings (keys vs values), booleans, null, numbers
    token_re = re.compile(
        r'(?P<key>&quot;(?:\\.|[^"\\])*&quot;)(?=\s*:)'
        r'|(?P<string>&quot;(?:\\.|[^"\\])*&quot;)'
        r'|(?P<bool>\b(?:true|false)\b)'
        r'|(?P<null>\bnull\b)'
        r'|(?P<number>-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)'
    )

    def _replace(match: re.Match[str]) -> str:
        if match.group("key"):
            return f'<span class="j-key">{match.group("key")}</span>'
        if match.group("string"):
            return f'<span class="j-str">{match.group("string")}</span>'
        if match.group("bool"):
            return f'<span class="j-bool">{match.group("bool")}</span>'
        if match.group("null"):
            return f'<span class="j-null">{match.group("null")}</span>'
        if match.group("number"):
            return f'<span class="j-num">{match.group("number")}</span>'
        return match.group(0)

    return token_re.sub(_replace, escaped)


def build_json_viewer_html(json_str: str, height_px: int = 380) -> str:
    """Build a self-contained HTML component with syntax-highlighted JSON and a working Copy button."""
    highlighted = _highlight_json_html(json_str)
    # Safe JS string literal
    js_payload = json.dumps(json_str)
    max_pre_height = max(180, height_px - 56)

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: transparent;
    font-family: 'Plus Jakarta Sans', sans-serif;
    overflow: hidden;
  }}
  .viewer-card {{
    background: rgba(255, 255, 255, 0.86);
    border: 1px solid rgba(167, 139, 250, 0.28);
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 8px 24px rgba(98, 86, 132, 0.08);
  }}
  .viewer-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 12px;
    background: linear-gradient(90deg, rgba(255, 232, 220, 0.55), rgba(235, 227, 255, 0.55), rgba(219, 249, 236, 0.55));
    border-bottom: 1px solid rgba(167, 139, 250, 0.20);
  }}
  .dots {{
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .dot {{
    width: 10px;
    height: 10px;
    border-radius: 50%;
  }}
  .dot.peach {{ background: #f4978e; }}
  .dot.lav   {{ background: #a78bfa; }}
  .dot.mint  {{ background: #34d399; }}
  .bar-label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #5d5873;
    margin-left: 6px;
    font-weight: 500;
  }}
  .copy-btn {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 12px;
    border-radius: 999px;
    border: 1px solid rgba(139, 92, 246, 0.30);
    background: rgba(255, 255, 255, 0.90);
    color: #4c1d95;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 11.5px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s ease;
  }}
  .copy-btn:hover {{
    transform: translateY(-1px);
    background: #ede9fe;
    box-shadow: 0 4px 12px rgba(139, 92, 246, 0.16);
  }}
  .copy-btn.copied {{
    background: #d1fae5;
    border-color: rgba(16, 185, 129, 0.45);
    color: #065f46;
  }}
  pre {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.6px;
    line-height: 1.58;
    padding: 14px 16px;
    max-height: {max_pre_height}px;
    overflow: auto;
    color: #3f3a54;
    white-space: pre;
    tab-size: 2;
  }}
  pre::-webkit-scrollbar {{ width: 8px; height: 8px; }}
  pre::-webkit-scrollbar-thumb {{
    background: linear-gradient(180deg, rgba(244,151,142,0.6), rgba(167,139,250,0.6));
    border-radius: 999px;
  }}
  .j-key  {{ color: #6d28d9; font-weight: 600; }}
  .j-str  {{ color: #047857; }}
  .j-num  {{ color: #c2410c; font-weight: 500; }}
  .j-bool {{ color: #2563eb; font-weight: 600; }}
  .j-null {{ color: #be123c; font-style: italic; font-weight: 500; }}
</style>
</head>
<body>
  <div class="viewer-card">
    <div class="viewer-bar">
      <div class="dots">
        <span class="dot peach"></span>
        <span class="dot lav"></span>
        <span class="dot mint"></span>
        <span class="bar-label">extracted.json</span>
      </div>
      <button id="copyBtn" class="copy-btn" onclick="copyJson()">Copy JSON</button>
    </div>
    <pre>{highlighted}</pre>
  </div>
  <script>
    const RAW_JSON = {js_payload};
    async function copyJson() {{
      const btn = document.getElementById('copyBtn');
      try {{
        await navigator.clipboard.writeText(RAW_JSON);
      }} catch (e) {{
        const ta = document.createElement('textarea');
        ta.value = RAW_JSON;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }}
      btn.textContent = '✓ Copied!';
      btn.classList.add('copied');
      setTimeout(() => {{
        btn.textContent = 'Copy JSON';
        btn.classList.remove('copied');
      }}, 1800);
    }}
  </script>
</body>
</html>
"""


def shimmer_skeleton_html() -> str:
    """CSS-only loading shimmer placeholder while AI extracts data."""
    return """
    <div class="shimmer-box">
      <div class="shimmer-line" style="width: 34%;"></div>
      <div class="shimmer-line" style="width: 78%;"></div>
      <div class="shimmer-line" style="width: 62%;"></div>
      <div class="shimmer-line" style="width: 88%;"></div>
      <div class="shimmer-line" style="width: 48%;"></div>
      <div class="shimmer-line" style="width: 72%;"></div>
      <div class="shimmer-line" style="width: 40%; margin-bottom: 0;"></div>
    </div>
    """

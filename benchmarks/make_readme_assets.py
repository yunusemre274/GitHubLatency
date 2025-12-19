from pathlib import Path
import pandas as pd
import math

ASSETS_DIR = Path("assets")
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

CSV = Path("benchmarks/latency.csv")
if not CSV.exists():
    raise SystemExit("benchmarks/latency.csv not found")

df = pd.read_csv(CSV)

# En son N noktayı çiz (README için ideal)
N = 40
df = df.tail(N).copy()

# Kolon isimleri farklıysa uyarlama:
# timestamp, latency_s, cpu_percent, ram_used_gb, ram_total_gb, model
if "latency_s" not in df.columns and "latency" in df.columns:
    df["latency_s"] = df["latency"]

# NaN temizliği
df["latency_s"] = pd.to_numeric(df["latency_s"], errors="coerce")
df = df.dropna(subset=["latency_s"])
if len(df) < 2:
    raise SystemExit("Not enough data points to draw a graph. Run Latency_test.py a few times.")

# --- 2A) CPU/RAM badge (SVG) ---
last = df.iloc[-1]

cpu = last.get("cpu_percent", "")
ram_used = last.get("ram_used_gb", "")
ram_total = last.get("ram_total_gb", "")

# Metinler
cpu_txt = f"CPU {cpu}%" if cpu != "" and not pd.isna(cpu) else "CPU n/a"
ram_txt = f"RAM {ram_used}/{ram_total}GB" if ram_used != "" and ram_total != "" and not pd.isna(ram_used) else "RAM n/a"

# Basit “pill” badge SVG
badge_w = 560
badge_h = 44
badge = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{badge_w}" height="{badge_h}" viewBox="0 0 {badge_w} {badge_h}">
  <defs>
    <linearGradient id="g" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="#1f2335"/>
      <stop offset="1" stop-color="#24283b"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" rx="12" ry="12" width="{badge_w}" height="{badge_h}" fill="url(#g)" />
  <text x="18" y="28" font-family="JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas" font-size="16" fill="#c0caf5">
    {cpu_txt}   •   {ram_txt}
  </text>
</svg>
"""
(ASSETS_DIR / "sys_badge.svg").write_text(badge, encoding="utf-8")

# --- 2B) Animated latency line chart (SVG) ---
# Grafik boyutları
W, H = 900, 240
PAD_L, PAD_R, PAD_T, PAD_B = 50, 20, 20, 40

vals = df["latency_s"].tolist()
vmin, vmax = min(vals), max(vals)
if math.isclose(vmin, vmax):
    vmax = vmin + 0.001

def x(i):
    return PAD_L + (W - PAD_L - PAD_R) * (i / (len(vals)-1))

def y(v):
    # yüksek latency aşağıya değil yukarıya? burada düşük yukarı olsun diye tersliyoruz
    return PAD_T + (H - PAD_T - PAD_B) * (1 - ((v - vmin) / (vmax - vmin)))

points = " ".join([f"{x(i):.2f},{y(v):.2f}" for i, v in enumerate(vals)])

# Son değer etiketi
last_v = vals[-1]
last_label = f"{last_v:.3f}s"

# stroke animasyonu: çizgi “draw” efekti
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="lineg" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="#7aa2f7"/>
      <stop offset="1" stop-color="#bb9af7"/>
    </linearGradient>
    <filter id="softShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="2" stdDeviation="2" flood-color="#000" flood-opacity="0.35"/>
    </filter>
  </defs>

  <!-- background -->
  <rect x="0" y="0" width="{W}" height="{H}" rx="16" ry="16" fill="#1f2335" />

  <!-- axes -->
  <line x1="{PAD_L}" y1="{H-PAD_B}" x2="{W-PAD_R}" y2="{H-PAD_B}" stroke="#414868" stroke-width="1"/>
  <line x1="{PAD_L}" y1="{PAD_T}" x2="{PAD_L}" y2="{H-PAD_B}" stroke="#414868" stroke-width="1"/>

  <!-- min/max labels -->
  <text x="{PAD_L}" y="{H-12}" font-family="JetBrains Mono, ui-monospace" font-size="12" fill="#a9b1d6">latest</text>
  <text x="{PAD_L}" y="{PAD_T+14}" font-family="JetBrains Mono, ui-monospace" font-size="12" fill="#a9b1d6">{vmax:.3f}s</text>
  <text x="{PAD_L}" y="{H-PAD_B+16}" font-family="JetBrains Mono, ui-monospace" font-size="12" fill="#a9b1d6">{vmin:.3f}s</text>

  <!-- line path -->
  <polyline id="latline" points="{points}" fill="none" stroke="url(#lineg)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" filter="url(#softShadow)"
    stroke-dasharray="2000" stroke-dashoffset="2000">
    <animate attributeName="stroke-dashoffset" from="2000" to="0" dur="1.2s" fill="freeze" />
  </polyline>

  <!-- moving dot along the line (approx: animate x/y between last 2 points) -->
  <circle r="5" fill="#c0caf5" opacity="0.95">
    <animate attributeName="cx" dur="1.2s" fill="freeze" from="{x(len(vals)-2):.2f}" to="{x(len(vals)-1):.2f}" />
    <animate attributeName="cy" dur="1.2s" fill="freeze" from="{y(vals[-2]):.2f}" to="{y(vals[-1]):.2f}" />
  </circle>

  <!-- last value label -->
  <rect x="{x(len(vals)-1)-40:.2f}" y="{y(last_v)-28:.2f}" width="80" height="24" rx="8" ry="8" fill="#24283b" stroke="#414868"/>
  <text x="{x(len(vals)-1):.2f}" y="{y(last_v)-11:.2f}" text-anchor="middle"
        font-family="JetBrains Mono, ui-monospace" font-size="12" fill="#c0caf5">{last_label}</text>

  <!-- title -->
  <text x="24" y="32" font-family="JetBrains Mono, ui-monospace" font-size="16" fill="#c0caf5">Local LLM Latency (last {len(vals)} runs)</text>
</svg>
"""
(ASSETS_DIR / "latency.svg").write_text(svg, encoding="utf-8")

print("Generated:", ASSETS_DIR / "sys_badge.svg", "and", ASSETS_DIR / "latency.svg")

import json
import os
import matplotlib.pyplot as plt
from datetime import datetime
import numpy as np

OUTPUT_DIR = "public/figures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ===========================
# Load PA-STT fused data
# ===========================

try:
    with open("public/data/buildings.json") as f:
        buildings = json.load(f)["features"]

    with open("public/data/insar_points.json") as f:
        insar = json.load(f)["points"]
except FileNotFoundError:
    print("❌ Critical data files missing. Run extract_buildings.py and generate_dummy_insar.py first.")
    exit(1)

# ===========================
# Select most at-risk buildings
# ===========================

buildings_sorted = sorted(
    buildings,
    key=lambda b: b["properties"].get("risk_score", 0),
    reverse=True
)

TOP_N = 10
targets = buildings_sorted[:TOP_N]

print("🏗️ Top unstable buildings:")
for b in targets:
    print(f" - ID: {b['properties']['id']} | Risk Score: {b['properties']['risk_score']}")

# ===========================
# Spatial point-in-polygon
# ===========================

def is_inside(x, y, poly):
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        if ((poly[i][1] > y) != (poly[j][1] > y)) and \
           (x < (poly[j][0] - poly[i][0]) * (y - poly[i][1]) / (poly[j][1] - poly[i][1]) + poly[i][0]):
            c = not c
        j = i
    return c

# ===========================
# Generate Time-Series Plots
# ===========================

for building in targets:

    poly = building["geometry"]["coordinates"][0]
    bid = building["properties"]["id"]

    pts = [p for p in insar if is_inside(p["lon"], p["lat"], poly)]

    if len(pts) < 5:
        print(f"⚠️ Not enough points for building {bid} (found {len(pts)})")
        continue

    # Organize by date
    time_map = {}
    for p in pts:
        date = p["date"]
        time_map.setdefault(date, []).append(p["displacement_mm"])

    dates = sorted(time_map.keys())
    # Mean displacement per date
    disp = [np.mean(time_map[d]) for d in dates]

    # Note: If the dummy generator already provides cumulative or relative, 
    # we use it as is. In standard InSAR preprocessing, we usually plot 
    # Cumulative Displacement.
    
    # ===========================
    # Plotting Logic (IGARSS Standards)
    # ===========================

    plt.figure(figsize=(10, 5))
    plt.plot(dates, disp, "-o", color="#e11d48", linewidth=2, markersize=4, label="Cumulative Displacement")
    plt.fill_between(dates, disp, color="#e11d48", alpha=0.1)
    
    plt.xticks(rotation=45)
    plt.title(f"InSAR Time-Series Analysis - Building {bid}", fontsize=14, fontweight='bold')
    plt.ylabel("Vertical Displacement (mm)", fontsize=12)
    plt.xlabel("Acquisition Date", fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend()
    
    out = f"{OUTPUT_DIR}/building_{bid}_timeseries.png"
    plt.tight_layout()
    plt.savefig(out, dpi=300)
    plt.close()

    print(f"📈 Saved scientific plot: {out}")

print("\n✅ All IGARSS time-series figures generated successfully.")

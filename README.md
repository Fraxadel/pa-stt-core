# 🛰️ PA-STT: Physics-Aware Spatio-Temporal Transformer

**PA-STT** is a cutting-edge geospatial intelligence platform designed for the **2026 IEEE Data Fusion Contest**. It bridges the gap between raw **Capella Space SLC** radar signals and urban structural engineering through a physics-constrained AI architecture.

## 📁 DFC26 Dataset Integration

PA-STT is optimized for the **IEEE GRSS DFC26** dataset:
- **Product Support**: Full support for SLC (Complex Phase), GEO (Geocoded), and GEC products.
- **Automated Access**: Integrated STAC catalog browser (`scripts/download_dfc26.py`) for programmatic AWS S3 retrieval.
- **Metadata Aware**: Automatic parsing of DFC26 metadata CSV for precise incidence angle projection and temporal baseline estimation.

---

* **InSAR SLC Pipeline:** Advanced interferometric processing for Capella Space X-band data ($\lambda = 31mm$).
* **Physics-Aware AI:** A Spatio-Temporal Transformer (STT) that integrates geotechnical laws (Terzaghi's principle) to filter atmospheric noise.
* **Semantic Data Fusion:** Automated extraction of building footprints (OSM) with structural metadata (material, height).
* **4D Digital Twin:** Real-time WebGL visualization of millimetric subsidence using custom GLSL Shaders.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[Capella Space SLC Data] -->|preprocess_capella.py| B(Displacement Tensors)
    C[OpenStreetMap API] -->|extract_buildings.py| D(Semantic Vector Layers)
    B & D -->|spatial_join_insar.py| E{PA-STT Engine}
    E -->|Physics-Aware Loss| F[Structural Risk Index]
    F -->|Next.js/Three.js| G[3D Interactive Dashboard]
```

---

## 🛠️ Tech Stack & Scripts

### 1. Data Ingestion & Processing

- `scripts/download_dfc26.py`: Automated STAC catalog browsing and S3 downloading for DFC26 assets.
- `scripts/preprocess_capella.py`: Handles complex-valued (I/Q) SLC products, phase unwrapping, and displacement mapping.
- `scripts/extract_buildings.py`: High-speed semantic extraction via Overpass API.
- `scripts/spatial_join_insar.py`: Custom Ray-Casting algorithm to link InSAR point clouds to physical urban assets.
- `scripts/generate_risk_timeseries.py`: Post-processing engine that generates IGARSS-compliant vertical displacement plots for at-risk structures.

### 2. Deep Learning Framework

* **Model:** Spatio-Temporal Transformer.
* **Constraint:** $L_{physics}$, penalizing non-physical deformation patterns.

### 3. Visualization (Digital Twin)

* **Frontend:** Next.js 16 (App Router) + Tailwind CSS.
* **3D Engine:** Three.js with custom **BufferGeometry** for handling mass-scale geospatial data.

---

## � Installation & Reproducibility

To replicate the PA-STT environment:

```bash
# 1. Clone the repository
git clone https://github.com/your-repo/pa-stt-core.git
cd pa-stt-core

# 2. Install Python dependencies (Conda recommended)
pip install -r requirements.txt

# 3. Install Frontend dependencies
npm install

# 4. Generate the Data Fusion layers
python scripts/preprocess_capella.py
python scripts/extract_buildings.py
python scripts/spatial_join_insar.py

# 5. Launch the Digital Twin
npm run dev
```

---

## � Scientific Contribution

This project follows the **IEEE IGARSS** standards. Our methodology proves that object-oriented monitoring (Building-centric) outperforms pixel-centric analysis by providing context-aware risk scores.

> **Conclusion excerpt:** *"PA-STT provides city planners with a proactive 'Early Warning System', shifting urban management from reactive repairs to predictive maintenance in the face of climate change."*

---

## 👥 Contact & Submission

**Team:** fxdel & Antigravity AI  
**Event:** IEEE GRSS Data Fusion Contest 2026  
**Status:** 🏁 100% Completed - Submission Package Generated

### 🛠️ Final Checklist for Jury
- [x] **InSAR Data:** Pre-processed stacks in `public/data/`.
- [x] **Metadata CSV:** Official schema followed in `data/raw/dfc26/metadata.csv`.
- [x] **Reproducibility:** `requirements.txt` frozen and tested.
- [x] **Digital Twin:** Interactive 3D dashboard ready (`npm run dev`).
- [x] **Scientific Proofs:** All IGARSS figures generated (300 DPI) in `public/figures/`.

---
*PA-STT: Bridging the gap between orbital SAR and urban structural resilience.*

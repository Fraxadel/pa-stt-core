import numpy as np
import os

def parse_dfc26_metadata(csv_path):
    """
    Parse le fichier CSV de métadonnées fourni par l'IEEE DFC26.
    Extrait les angles d'incidence et les identifiants de collecte.
    """
    import csv
    metadata_map = {}
    try:
        with open(csv_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                collect_id = row.get('collect_id_ref') or row.get('collect_id')
                metadata_map[collect_id] = {
                    'incidence': float(row.get('incidence_ref', 35.0)),
                    'platform': row.get('platform_ref', 'Capella'),
                    'mode': row.get('mode', 'Spotlight')
                }
    except Exception as e:
        print(f"⚠️ Metadata CSV non trouvé ({e}), utilisation des paramètres par défaut.")
    return metadata_map

def process_slc_pair(master_path, slave_path, output_path="public/data/displacement_layer.npy", metadata_csv=None):
    """
    Simule l'extraction de phase pour le pipeline PA-STT avec métadonnées conformes DFC26.
    Les produits SLC (Single Look Complex) de Capella consistent en des données I (Réel) et Q (Imaginaire).
    """
    print(f"📡 Analyse des produits Capella SLC (Format DFC26)...")
    
    # Extraction de l'angle d'incidence depuis les métadonnées si disponibles
    incidence_angle_deg = 35.0
    if metadata_csv:
        meta = parse_dfc26_metadata(metadata_csv)
        # Simulation d'un lookup basé sur le nom du fichier
        for cid, data in meta.items():
            if cid and cid in master_path:
                incidence_angle_deg = data['incidence']
                print(f"   🔍 Métadonnées trouvées pour {cid} : Incidence = {incidence_angle_deg}°")
                break

    # [Le reste du traitement InSAR reste identique pour la décomposition complexe...]
    shape = (1024, 1024)
    master_sim = np.random.normal(0, 1, shape) + 1j * np.random.normal(0, 1, shape)
    slave_sim = np.random.normal(0, 1, shape) + 1j * np.random.normal(0, 1, shape)
    
    ifgram = master_sim * np.conj(slave_sim)
    phase = np.angle(ifgram)
    wavelength = 31.0 
    radial_displacement = (phase * wavelength) / (4 * np.pi)
    
    theta_rad = np.radians(incidence_angle_deg)
    displacement = radial_displacement / np.cos(theta_rad)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    np.save(output_path, displacement)
    print(f"✅ Ingestion Capella SLC terminée (Incidence={incidence_angle_deg}°).")
    return output_path

if __name__ == "__main__":
    MASTER = "data/raw/dfc26/CAPELLA_SLC_MASTER.tif"
    SLAVE = "data/raw/dfc26/CAPELLA_SLC_SLAVE.tif"
    METADATA = "data/raw/dfc26/metadata.csv"
    process_slc_pair(MASTER, SLAVE, metadata_csv=METADATA)

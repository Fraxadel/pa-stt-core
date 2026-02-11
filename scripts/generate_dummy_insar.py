import json
import random
import os
from datetime import datetime, timedelta

def generate_dummy_insar(bbox, count=200, dates_count=12, output_file="public/data/insar_points.json"):
    """
    Génère des points InSAR temporels fictifs dans la zone d'étude.
    Chaque point contient une série de mesures (date, déplacement).
    """
    points = []
    min_lat, min_lon, max_lat, max_lon = bbox
    
    # Génération des dates
    base_date = datetime(2025, 1, 1)
    dates = [(base_date + timedelta(days=30*i)).strftime("%Y-%m-%d") for i in range(dates_count)]

    for i in range(count):
        lon = random.uniform(min_lon, max_lon)
        lat = random.uniform(min_lat, max_lat)
        
        # Simuler une zone de subsidence au centre
        dist_to_center = ((lon - (min_lon + max_lon)/2)**2 + (lat - (min_lat + max_lat)/2)**2)**0.5
        
        # Vélocité annuelle (mm/an)
        velocity = random.uniform(-1, 1)
        if dist_to_center < 0.002:
            velocity -= random.uniform(8, 18) # Subsidence
            
        # Création des entrées pour chaque date (format attendu par generate_risk_timeseries.py)
        for d in dates:
            # Calcul du déplacement cumulé avec bruit
            months = dates.index(d)
            # déplacement_mm = (velocity / 12) * months + noise
            displacement = (velocity / 12.0) * months + random.uniform(-0.5, 0.5)
            
            points.append({
                "id": f"PS-{i:04d}",
                "lon": lon,
                "lat": lat,
                "date": d,
                "displacement_mm": round(displacement, 3),
                "velocity": round(velocity, 2),
                "coherence": round(random.uniform(0.7, 0.99), 2)
            })

    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({"points": points}, f, indent=2)
    
    print(f"✅ {count} points avec {dates_count} dates ({len(points)} mesures) générés dans {output_file}")

if __name__ == "__main__":
    TOULOUSE_BBOX = (43.599, 1.439, 43.601, 1.441)
    generate_dummy_insar(TOULOUSE_BBOX)

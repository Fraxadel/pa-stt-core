import json
import os

def is_point_in_path(x, y, poly):
    """
    Algorithme de ray-casting pour vérifier si un point (x, y) est dans un polygone.
    """
    num = len(poly)
    j = num - 1
    c = False
    for i in range(num):
        if ((poly[i][1] > y) != (poly[j][1] > y)) and \
                (x < (poly[j][0] - poly[i][0]) * (y - poly[i][1]) / (poly[j][1] - poly[i][1]) + poly[i][0]):
            c = not c
        j = i
    return c

def spatial_join(buildings_file="public/data/buildings.json", insar_file="public/data/insar_points.json"):
    """
    Jointure spatiale entre les bâtiments (polygones) et les points InSAR.
    Attribue une vélocité moyenne et un score de risque à chaque bâtiment.
    """
    if not os.path.exists(buildings_file) or not os.path.exists(insar_file):
        print("❌ Fichiers manquants. Assurez-vous d'avoir exécuté l'extraction et la génération de points.")
        return

    with open(buildings_file, 'r', encoding='utf-8') as f:
        buildings_geojson = json.load(f)
    
    with open(insar_file, 'r', encoding='utf-8') as f:
        insar_data = json.load(f)
    
    insar_points = insar_data['points']
    
    print(f"🔄 Début de la jointure spatiale ({len(buildings_geojson['features'])} bâtiments, {len(insar_points)} points)...")
    
    join_count = 0
    for feature in buildings_geojson['features']:
        original_poly = feature['geometry']['coordinates'][0]
        
        # --- Optimisation DFC : Buffer de sécurité interne ---
        # On réduit légèrement le polygone virtuellement pour éviter les points de bordure bruyants (diffraction)
        # Simulation d'un buffer simple en utilisant le centroid
        lons = [p[0] for p in original_poly]
        lats = [p[1] for p in original_poly]
        cent_lon, cent_lat = sum(lons)/len(lons), sum(lats)/len(lats)
        
        # Nouveau polygone "sécurisé" (shrink de 5%)
        safe_poly = [[p[0] + (cent_lon - p[0])*0.05, p[1] + (cent_lat - p[1])*0.05] for p in original_poly]
        
        # Trouver les points InSAR à l'intérieur de ce périmètre sécurisé
        building_points_velocities = []
        for p in insar_points:
            if is_point_in_path(p['lon'], p['lat'], safe_poly):
                building_points_velocities.append(p['velocity'])
        
        if building_points_velocities:
            avg_v = sum(building_points_velocities) / len(building_points_velocities)
            min_v = min(building_points_velocities) # La subsidence est négative
            
            # Score de risque de 0 à 1 (basé sur une subsidence max de -20mm/an)
            risk_score = min(1.0, abs(min(0, min_v)) / 20.0)
            
            feature['properties']['avg_velocity'] = round(avg_v, 2)
            feature['properties']['min_velocity'] = round(min_v, 2)
            feature['properties']['risk_score'] = round(risk_score, 2)
            feature['properties']['insar_points_count'] = len(building_points_velocities)
            join_count += 1
        else:
            feature['properties']['risk_score'] = 0.0

    with open(buildings_file, 'w', encoding='utf-8') as f:
        json.dump(buildings_geojson, f, indent=2)
    
    print(f"✅ Jointure terminée. {join_count} bâtiments mis à jour avec des données InSAR.")

if __name__ == "__main__":
    spatial_join()

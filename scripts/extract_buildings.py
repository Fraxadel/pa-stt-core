import requests
import json
import os

def extract_buildings_osm(bbox, output_file="public/data/buildings.json"):
    """
    Extrait les bâtiments via l'API Overpass et les convertit en format JSON Three.js compatible.
    bbox: (min_lat, min_lon, max_lat, max_lon)
    """
    print(f"📡 Requête Overpass pour la zone : {bbox}")
    
    overpass_url = "http://overpass-api.de/api/interpreter"
    overpass_query = f"""
    [out:json][timeout:25];
    (
      way["building"]({bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]});
      relation["building"]({bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]});
    );
    out body;
    >;
    out skel qt;
    """

    response = requests.post(overpass_url, data={'data': overpass_query})
    
    if response.status_code != 200:
        print(f"❌ Erreur API Overpass : {response.status_code}")
        return

    data = response.json()
    
    # Mapping des noeuds pour reconstruction des polygones
    nodes = {n['id']: (n['lon'], n['lat']) for n in data['elements'] if n['type'] == 'node'}
    
    buildings_features = []
    
    for element in data['elements']:
        if element['type'] == 'way' and 'tags' in element:
            tags = element['tags']
            if 'nodes' in element:
                coords = []
                for node_id in element['nodes']:
                    if node_id in nodes:
                        coords.append(nodes[node_id])
                
                if len(coords) < 3:
                    continue

                # Calcul hauteur (fallback si absent)
                levels = tags.get('building:levels', 1)
                try:
                    levels = int(levels)
                except (ValueError, TypeError):
                    levels = 1
                
                height = float(tags.get('height', levels * 3.5))
                
                feature = {
                    "type": "Feature",
                    "properties": {
                        "id": element['id'],
                        "type": tags.get('building', 'yes'),
                        "height": height,
                        "levels": tags.get('building:levels', 'unknown'),
                        "material": tags.get('building:material', 'standard'),
                        # Ajout d'un score de risque fictif pour la démo DFC
                        "risk_score": 0.0 
                    },
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [coords]
                    }
                }
                buildings_features.append(feature)

    geojson = {
        "type": "FeatureCollection",
        "metadata": {
            "bbox": bbox,
            "count": len(buildings_features),
            "engine": "PA-STT-Extractor v1.0"
        },
        "features": buildings_features
    }

    # S'assurer que le dossier existe
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(geojson, f, indent=2)

    print(f"✅ Extraction réussie : {len(buildings_features)} bâtiments sauvegardés dans {output_file}")

if __name__ == "__main__":
    # Exemple : Centre-ville de Toulouse (Zone InSAR test) - Zone ultra-réduite pour éviter timeout 504
    TOULOUSE_BBOX = (43.599, 1.439, 43.601, 1.441)
    extract_buildings_osm(TOULOUSE_BBOX)

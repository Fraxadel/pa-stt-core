import os
import requests
import json
from pystac_client import Client
import boto3
from botocore import UNSIGNED
from botocore.config import Config

def download_dfc26_data(catalog_url="https://capella-open-data.s3.amazonaws.com/stac/catalog.json", 
                      collection="capella-open-data",
                      bbox=[1.43, 43.59, 1.45, 43.61], # Toulouse center approx
                      output_dir="data/raw/dfc26"):
    """
    Explore le catalogue STAC du DFC26 et télécharge les produits SLC/GEO.
    Note: L'URL du catalogue pour le DFC26 sera mise à jour selon les instructions officielles.
    """
    print(f"📡 Exploration du catalogue STAC : {catalog_url}")
    
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        catalog = Client.open(catalog_url)
        # Recherche par BBOX et type de produit
        search = catalog.search(
            collections=[collection],
            bbox=bbox,
            max_items=10
        )
        
        items = list(search.get_all_items())
        print(f"✅ {len(items)} items trouvés pour la zone spécifiée.")
        
        s3 = boto3.client('s3', config=Config(signature_version=UNSIGNED))

        for item in items:
            print(f"📦 Traitement de l'item : {item.id}")
            # On privilégie les produits SLC pour le pipeline PA-STT
            assets = item.assets
            
            for asset_key, asset_val in assets.items():
                if asset_key in ['SLC', 'GEO', 'metadata']:
                    file_url = asset_val.href
                    # Parsing de l'URL S3 (s3://bucket/key)
                    if file_url.startswith('s3://'):
                        parts = file_url.replace('s3://', '').split('/')
                        bucket = parts[0]
                        key = '/'.join(parts[1:])
                        
                        target_path = os.path.join(output_dir, item.id, os.path.basename(key))
                        os.makedirs(os.path.dirname(target_path), exist_ok=True)
                        
                        print(f"   📥 Téléchargement de {asset_key} depuis S3...")
                        s3.download_file(bucket, key, target_path)
    
    except Exception as e:
        print(f"❌ Erreur lors de l'accès au catalogue : {e}")
        print("💡 Simulation du mode 'Manual Ingestion' pour le pipeline...")

if __name__ == "__main__":
    # Toulouse center BBOX for DFC26 Demo
    TOULOUSE_BBOX = [1.432, 43.595, 1.448, 43.605]
    download_dfc26_data(bbox=TOULOUSE_BBOX)

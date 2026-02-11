import os
import shutil

def cleanup_for_submission(base_dir="."):
    """
    Supprime les fichiers temporaires, caches et dossiers lourds 
    pour préparer l'archive ZIP de soumission IEEE DFC26.
    """
    print(f"🧹 Nettoyage du projet PA-STT pour soumission...")
    
    # Liste des dossiers à supprimer
    dirs_to_remove = [
        '.next',
        'node_modules',
        '__pycache__',
        '.ipynb_checkpoints',
        'tmp'
    ]
    
    # Parcours récursif pour les __pycache__
    for root, dirs, files in os.walk(base_dir):
        for d in dirs:
            if d in dirs_to_remove:
                path = os.path.join(root, d)
                print(f"   🗑️ Supprimé : {path}")
                shutil.rmtree(path, ignore_errors=True)

    print("\n✅ Nettoyage terminé.")
    print("💡 Vous pouvez maintenant créer votre ZIP sans les fichiers de build/dépendances.")
    print("💡 Rappel : Le jury réinstallera les dépendances via `npm install` et `pip install -r requirements.txt`.")

if __name__ == "__main__":
    cleanup_for_submission()

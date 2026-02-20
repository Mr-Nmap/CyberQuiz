"""
Hilfsfunktionen für Ressourcen-Pfade in EXE-Dateien
Stellt sicher, dass Dateipfade sowohl im Development als auch in der EXE funktionieren
"""

import os
import sys
from pathlib import Path

def get_resource_path(relative_path):
    """
    Gibt den absoluten Pfad zu einer Ressource zurück.
    Funktioniert sowohl im Development als auch in der kompilierten EXE.
    
    Args:
        relative_path (str): Relativer Pfad zur Ressource
        
    Returns:
        str: Absoluter Pfad zur Ressource
    """
    try:
        # PyInstaller erstellt einen temporären Ordner und speichert den Pfad in _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        # Normaler Development-Modus
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_path, relative_path)

def get_data_dir():
    """
    Gibt den Pfad zum data/ Verzeichnis zurück.
    
    Returns:
        str: Pfad zum data/ Verzeichnis
    """
    return get_resource_path("data")

def ensure_data_dir():
    """
    Stellt sicher, dass das data/ Verzeichnis existiert.
    Erstellt es falls nötig.
    
    Returns:
        str: Pfad zum data/ Verzeichnis
    """
    data_dir = get_data_dir()
    os.makedirs(data_dir, exist_ok=True)
    return data_dir

def get_app_dir():
    """
    Gibt das Verzeichnis zurück, in dem sich die App befindet.
    Für EXE: Das Verzeichnis der EXE-Datei
    Für Development: Das Projektverzeichnis
    
    Returns:
        str: App-Verzeichnis
    """
    if getattr(sys, 'frozen', False):
        # EXE-Modus: Verzeichnis der EXE-Datei
        return os.path.dirname(sys.executable)
    else:
        # Development-Modus: Projektverzeichnis
        return os.path.dirname(os.path.abspath(__file__))

def get_writable_data_path(filename):
    """
    Gibt einen beschreibbaren Pfad für Datendateien zurück.
    
    In EXE: Neben der EXE-Datei in einem 'data' Ordner
    In Development: Im normalen data/ Ordner
    
    Args:
        filename (str): Name der Datei (z.B. "questions.json")
        
    Returns:
        str: Beschreibbarer Pfad zur Datei
    """
    if getattr(sys, 'frozen', False):
        # EXE-Modus: Beschreibbarer Ordner neben der EXE
        app_dir = get_app_dir()
        data_dir = os.path.join(app_dir, "data")
        os.makedirs(data_dir, exist_ok=True)
        return os.path.join(data_dir, filename)
    else:
        # Development-Modus: Normaler data/ Ordner
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", filename)

def get_readable_data_path(filename):
    """
    Gibt einen lesbaren Pfad für Datendateien zurück.
    Versucht zuerst beschreibbaren Pfad, dann eingebettete Ressourcen.
    
    Args:
        filename (str): Name der Datei (z.B. "questions.json")
        
    Returns:
        str: Pfad zur Datei (beschreibbar oder eingebettet)
    """
    # Zuerst beschreibbaren Pfad prüfen
    writable_path = get_writable_data_path(filename)
    if os.path.exists(writable_path):
        return writable_path
    
    # Dann eingebettete Ressource prüfen
    resource_path = get_resource_path(f"data/{filename}")
    if os.path.exists(resource_path):
        return resource_path
    
    # Fallback: Beschreibbaren Pfad zurückgeben (für neue Dateien)
    return writable_path

def copy_resource_to_writable(filename):
    """
    Kopiert eine eingebettete Ressource in den beschreibbaren Bereich.
    
    Args:
        filename (str): Name der Datei
        
    Returns:
        bool: True wenn erfolgreich kopiert
    """
    try:
        resource_path = get_resource_path(f"data/{filename}")
        writable_path = get_writable_data_path(filename)
        
        if os.path.exists(resource_path) and not os.path.exists(writable_path):
            import shutil
            shutil.copy2(resource_path, writable_path)
            return True
    except Exception as e:
        print(f"Fehler beim Kopieren von {filename}: {e}")
    
    return False

# Beispiel-Verwendung:
if __name__ == "__main__":
    print("Resource Path Helper - Test")
    print("=" * 30)
    print(f"App Directory: {get_app_dir()}")
    print(f"Data Directory: {get_data_dir()}")
    print(f"Sample Resource: {get_resource_path('data/questions.json')}")
    print(f"Is Frozen (EXE): {getattr(sys, 'frozen', False)}")

# Alias for compatibility
resource_path = get_resource_path


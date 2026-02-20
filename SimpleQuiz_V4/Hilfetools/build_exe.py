"""
SimpleQuiz V4 - EXE Builder Script
Erstellt eine standalone .exe mit PyInstaller
"""
import PyInstaller.__main__
import os
import sys

# Projekt-Root (eine Ebene höher als Tools-Ordner)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# PyInstaller Argumente
args = [
    'app_mvc.py',                           # Hauptdatei
    '--name=SimpleQuiz_V4',                 # Name der EXE
    '--onefile',                            # Alles in eine Datei
    '--windowed',                           # Kein Console-Fenster
    '--icon=app_icon.ico',                  # Icon
    
    # Daten hinzufügen
    '--add-data=data;data',
    '--add-data=screenshots;screenshots',
    '--add-data=VERSION.txt;.',
    '--add-data=config.json;.',
    
    # Source-Code hinzufügen
    '--add-data=src;src',
    
    # Versteckte Imports (falls nötig)
    '--hidden-import=PIL._tkinter_finder',
    '--hidden-import=tkinter',
    '--hidden-import=tkinter.ttk',
    
    # Optimierungen
    '--clean',                              # Clean PyInstaller cache
    '--noconfirm',                          # Überschreibe ohne Nachfrage
    
    # Ausgabe
    f'--distpath={os.path.join(project_root, "dist")}',
    f'--workpath={os.path.join(project_root, "build")}',
    f'--specpath={project_root}',
]

print("=" * 60)
print("SimpleQuiz V4 - EXE Builder")
print("=" * 60)
print(f"Projekt-Root: {project_root}")
print(f"Wechsle zu: {project_root}")
print(f"Building EXE...")
print("=" * 60)

# Wechsle ins Projekt-Root Verzeichnis
os.chdir(project_root)

# Starte PyInstaller
PyInstaller.__main__.run(args)

print("=" * 60)
print("✅ Build abgeschlossen!")
print(f"📦 EXE befindet sich in: {os.path.join(project_root, 'dist', 'SimpleQuiz_V4.exe')}")
print("=" * 60)

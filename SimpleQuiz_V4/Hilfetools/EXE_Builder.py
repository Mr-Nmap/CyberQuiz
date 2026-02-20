#!/usr/bin/env python3
"""
SimpleQuiz EXE Builder - Grafisches Tool zur EXE-Erstellung
Erstellt von: Cascade AI Assistant
Version: 1.0
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import subprocess
import os
import sys
import threading
import time
from pathlib import Path

class EXEBuilder:
    def __init__(self, root):
        self.root = root
        self.root.title("SimpleQuiz EXE Builder v1.0")
        self.root.geometry("800x600")
        self.root.minsize(700, 500)
        
        # Variablen
        self.project_path = tk.StringVar()
        self.output_name = tk.StringVar(value="SimpleQuiz")
        self.include_console = tk.BooleanVar(value=False)
        self.include_data = tk.BooleanVar(value=True)
        self.clean_build = tk.BooleanVar(value=True)
        self.optimize_size = tk.BooleanVar(value=True)  # NEU: Größen-Optimierung
        self.add_icon = tk.BooleanVar(value=False)
        self.icon_path = tk.StringVar()
        
        # Standard-Pfad setzen
        default_path = Path(__file__).parent / "Python"
        if default_path.exists():
            self.project_path.set(str(default_path))
        
        self.setup_ui()
        
    def setup_ui(self):
        """Erstellt die Benutzeroberfläche"""
        
        # Hauptframe
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Grid-Konfiguration
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        row = 0
        
        # Titel
        title_label = ttk.Label(main_frame, text="🚀 SimpleQuiz EXE Builder", 
                               font=("Segoe UI", 16, "bold"))
        title_label.grid(row=row, column=0, columnspan=3, pady=(0, 20))
        row += 1
        
        # Projekt-Pfad
        ttk.Label(main_frame, text="Projekt-Pfad:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.project_path, width=50).grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 5))
        ttk.Button(main_frame, text="Durchsuchen", command=self.browse_project).grid(row=row, column=2, pady=5)
        row += 1
        
        # Output-Name
        ttk.Label(main_frame, text="EXE-Name:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.output_name, width=30).grid(row=row, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        row += 1
        
        # Optionen-Frame
        options_frame = ttk.LabelFrame(main_frame, text="Build-Optionen", padding="10")
        options_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        options_frame.columnconfigure(0, weight=1)
        row += 1
        
        # Checkboxen
        ttk.Checkbutton(options_frame, text="Konsolen-Fenster anzeigen (für Debugging)", 
                       variable=self.include_console).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        ttk.Checkbutton(options_frame, text="Data-Ordner einbinden (empfohlen)", 
                       variable=self.include_data).grid(row=1, column=0, sticky=tk.W, pady=2)
        
        ttk.Checkbutton(options_frame, text="Alte Build-Dateien löschen", 
                       variable=self.clean_build).grid(row=2, column=0, sticky=tk.W, pady=2)
        
        ttk.Checkbutton(options_frame, text="Größen-Optimierung aktivieren (empfohlen für kleinere EXE)", 
                       variable=self.optimize_size).grid(row=3, column=0, sticky=tk.W, pady=2)
        
        ttk.Checkbutton(options_frame, text="Icon hinzufügen", 
                       variable=self.add_icon, command=self.toggle_icon).grid(row=4, column=0, sticky=tk.W, pady=2)
        
        # Icon-Pfad (initial versteckt)
        self.icon_frame = ttk.Frame(options_frame)
        self.icon_frame.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=5)
        self.icon_frame.columnconfigure(1, weight=1)
        
        ttk.Label(self.icon_frame, text="Icon-Datei:").grid(row=0, column=0, sticky=tk.W, padx=(20, 5))
        ttk.Entry(self.icon_frame, textvariable=self.icon_path, width=40).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(self.icon_frame, text="...", command=self.browse_icon).grid(row=0, column=2)
        
        self.icon_frame.grid_remove()  # Initial verstecken
        
        # Build-Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=3, pady=20)
        row += 1
        
        ttk.Button(button_frame, text="🔧 PyInstaller prüfen", 
                  command=self.check_pyinstaller).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="🚀 EXE erstellen", 
                  command=self.build_exe, style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="📁 Output-Ordner öffnen", 
                  command=self.open_output_folder).pack(side=tk.LEFT, padx=5)
        
        # Log-Ausgabe
        log_frame = ttk.LabelFrame(main_frame, text="Build-Log", padding="5")
        log_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(row, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Progress Bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=row+1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Initial-Log
        self.log("🎯 SimpleQuiz EXE Builder bereit!")
        self.log("📁 Projekt-Pfad: " + self.project_path.get())
        
    def toggle_icon(self):
        """Zeigt/versteckt Icon-Optionen"""
        if self.add_icon.get():
            self.icon_frame.grid()
        else:
            self.icon_frame.grid_remove()
    
    def browse_project(self):
        """Projekt-Ordner auswählen"""
        folder = filedialog.askdirectory(title="Projekt-Ordner auswählen")
        if folder:
            self.project_path.set(folder)
            self.log(f"📁 Projekt-Pfad geändert: {folder}")
    
    def browse_icon(self):
        """Icon-Datei auswählen"""
        file = filedialog.askopenfilename(
            title="Icon-Datei auswählen",
            filetypes=[("Icon-Dateien", "*.ico"), ("Alle Dateien", "*.*")]
        )
        if file:
            self.icon_path.set(file)
            self.log(f"🎨 Icon ausgewählt: {file}")
    
    def log(self, message):
        """Nachricht zum Log hinzufügen"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def check_pyinstaller(self):
        """Prüft PyInstaller-Installation"""
        self.log("🔍 Prüfe PyInstaller-Installation...")
        
        try:
            result = subprocess.run([sys.executable, "-m", "pip", "show", "pyinstaller"], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                # Version extrahieren
                for line in result.stdout.split('\n'):
                    if line.startswith('Version:'):
                        version = line.split(':')[1].strip()
                        self.log(f"✅ PyInstaller gefunden: Version {version}")
                        return True
            else:
                self.log("❌ PyInstaller nicht installiert!")
                if messagebox.askyesno("PyInstaller installieren", 
                                     "PyInstaller ist nicht installiert. Jetzt installieren?"):
                    self.install_pyinstaller()
                return False
                
        except Exception as e:
            self.log(f"❌ Fehler beim Prüfen: {e}")
            return False
    
    def install_pyinstaller(self):
        """Installiert PyInstaller"""
        self.log("📦 Installiere PyInstaller...")
        self.progress.start()
        
        def install():
            try:
                result = subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], 
                                      capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log("✅ PyInstaller erfolgreich installiert!")
                else:
                    self.log(f"❌ Installation fehlgeschlagen: {result.stderr}")
                    
            except Exception as e:
                self.log(f"❌ Installationsfehler: {e}")
            
            finally:
                self.progress.stop()
        
        threading.Thread(target=install, daemon=True).start()
    
    def build_exe(self):
        """Erstellt die EXE-Datei"""
        if not self.project_path.get():
            messagebox.showerror("Fehler", "Bitte wählen Sie einen Projekt-Pfad aus!")
            return
        
        project_dir = Path(self.project_path.get())
        
        # Suche nach app_mvc.py oder app.py
        app_file = project_dir / "app_mvc.py"
        if not app_file.exists():
            app_file = project_dir / "app.py"
        
        if not app_file.exists():
            messagebox.showerror("Fehler", f"app_mvc.py oder app.py nicht gefunden in:\n{project_dir}")
            return
        
        self.log("🚀 Starte EXE-Erstellung...")
        self.log(f"📄 Verwende: {app_file.name}")
        self.progress.start()
        
        # Build in separatem Thread
        threading.Thread(target=self._build_thread, args=(app_file,), daemon=True).start()
    
    def _build_thread(self, app_file):
        """Build-Prozess in separatem Thread"""
        try:
            project_dir = Path(self.project_path.get())
            
            # PyInstaller-Befehl zusammenstellen
            cmd = [sys.executable, "-m", "PyInstaller"]
            
            # Basis-Optionen
            cmd.extend(["--onefile"])
            
            if not self.include_console.get():
                cmd.append("--windowed")
            
            cmd.extend(["--name", self.output_name.get()])
            
            if self.include_data.get():
                data_dir = project_dir / "data"
                if data_dir.exists():
                    cmd.extend(["--add-data", f"{data_dir};data"])
                    self.log("📁 Data-Ordner wird eingebunden")
            
            if self.clean_build.get():
                cmd.append("--clean")
            
            if self.add_icon.get() and self.icon_path.get():
                cmd.extend(["--icon", self.icon_path.get()])
                self.log(f"🎨 Icon wird hinzugefügt: {self.icon_path.get()}")
            
            # Hidden imports für benötigte Module
            cmd.extend([
                "--hidden-import", "PIL",
                "--hidden-import", "PIL.Image", 
                "--hidden-import", "PIL.ImageTk"
            ])
            
            # OPTIMIERUNGEN FÜR KLEINERE EXE-GRÖSSE (optional)
            if self.optimize_size.get():
                self.log("🔧 Aktiviere Größen-Optimierungen...")
                
                # 1. UPX-Kompression (falls verfügbar)
                cmd.append("--upx-dir=upx")  # Falls UPX installiert ist
                
                # 2. Strip-Option (entfernt Debug-Symbole)
                cmd.append("--strip")
                
                # 3. Exclude ungenutzte Module (reduziert Größe erheblich)
                excluded_modules = [
                    "matplotlib",
                    "numpy",
                    "pandas",
                    "scipy",
                    "pytest",
                    "setuptools",
                    "distutils",
                    "email",
                    "xml.etree",
                    "unittest",
                    "pydoc",
                    "doctest",
                    "asyncio",
                    "multiprocessing",
                    "concurrent",
                    "ctypes.test",
                    "lib2to3",
                    "tkinter.test",
                    "test"
                ]
                
                for module in excluded_modules:
                    cmd.extend(["--exclude-module", module])
                
                self.log(f"📦 {len(excluded_modules)} ungenutzte Module werden ausgeschlossen")
                
                self.log("✅ Größen-Optimierungen aktiviert (EXE wird deutlich kleiner!)")
            else:
                self.log("ℹ️ Größen-Optimierungen deaktiviert")
            
            # App-Datei (verwende die gefundene Datei)
            cmd.append(str(app_file))
            
            self.log(f"🔧 Befehl: {' '.join(cmd)}")
            
            # Arbeitsverzeichnis wechseln
            original_cwd = os.getcwd()
            os.chdir(project_dir)
            
            try:
                # PyInstaller ausführen
                process = subprocess.Popen(cmd, stdout=subprocess.PIPE, 
                                         stderr=subprocess.STDOUT, text=True, 
                                         universal_newlines=True)
                
                # Output in Echtzeit anzeigen
                for line in process.stdout:
                    self.log(line.strip())
                
                process.wait()
                
                if process.returncode == 0:
                    exe_path = project_dir / "dist" / f"{self.output_name.get()}.exe"
                    if exe_path.exists():
                        size_mb = exe_path.stat().st_size / (1024 * 1024)
                        self.log(f"✅ EXE erfolgreich erstellt!")
                        self.log(f"📁 Pfad: {exe_path}")
                        self.log(f"📊 Größe: {size_mb:.1f} MB")
                        
                        messagebox.showinfo("Erfolg", 
                                          f"EXE erfolgreich erstellt!\n\n"
                                          f"Pfad: {exe_path}\n"
                                          f"Größe: {size_mb:.1f} MB")
                    else:
                        self.log("❌ EXE-Datei nicht gefunden!")
                else:
                    self.log(f"❌ Build fehlgeschlagen (Exit Code: {process.returncode})")
                    
            finally:
                os.chdir(original_cwd)
                
        except Exception as e:
            self.log(f"❌ Build-Fehler: {e}")
            messagebox.showerror("Build-Fehler", f"Fehler beim Erstellen der EXE:\n{e}")
        
        finally:
            self.progress.stop()
    
    def open_output_folder(self):
        """Öffnet den Output-Ordner"""
        if not self.project_path.get():
            messagebox.showwarning("Warnung", "Kein Projekt-Pfad ausgewählt!")
            return
        
        dist_folder = Path(self.project_path.get()) / "dist"
        if dist_folder.exists():
            os.startfile(str(dist_folder))
            self.log(f"📁 Output-Ordner geöffnet: {dist_folder}")
        else:
            messagebox.showinfo("Info", "Output-Ordner existiert noch nicht.\nErstellen Sie zuerst eine EXE!")

def main():
    """Hauptfunktion"""
    root = tk.Tk()
    
    # Style konfigurieren
    style = ttk.Style()
    if "Accent.TButton" not in style.theme_names():
        style.configure("Accent.TButton", foreground="white", background="#0078d4")
    
    app = EXEBuilder(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()

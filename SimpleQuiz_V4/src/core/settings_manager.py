import json
import os
import tkinter as tk

class SettingsManager:
    """Verwaltet Anwendungseinstellungen wie Fenstergröße, Position und Schriftgröße"""
    
    def __init__(self, settings_file="settings.json"):
        self.settings_file = settings_file
        self.default_settings = {
            "window": {
                "width": 800,
                "height": 600,
                "x": 100,
                "y": 100
            },
            "font": {
                "size": 10
            },
            "glossary_window": {
                "width": 600,
                "height": 500,
                "x": 150,
                "y": 150
            }
        }
        self.settings = self.load_settings()
    
    def load_settings(self):
        """Lädt Einstellungen aus der JSON-Datei"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    # Merge mit Default-Einstellungen für fehlende Schlüssel
                    return self._merge_settings(self.default_settings, loaded_settings)
            else:
                return self.default_settings.copy()
        except Exception as e:
            print(f"Fehler beim Laden der Einstellungen: {e}")
            return self.default_settings.copy()
    
    def save_settings(self):
        """Speichert aktuelle Einstellungen in die JSON-Datei"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Fehler beim Speichern der Einstellungen: {e}")
    
    def _merge_settings(self, default, loaded):
        """Führt Default- und geladene Einstellungen zusammen"""
        result = default.copy()
        for key, value in loaded.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key].update(value)
            else:
                result[key] = value
        return result
    
    def get_window_geometry(self, window_name="window"):
        """Gibt Fenstergeometrie als String zurück"""
        settings = self.settings.get(window_name, self.default_settings["window"])
        return f"{settings['width']}x{settings['height']}+{settings['x']}+{settings['y']}"
    
    def save_window_geometry(self, window, window_name="window"):
        """Speichert aktuelle Fenstergeometrie"""
        try:
            geometry = window.geometry()
            # Parse geometry string: "800x600+100+50"
            size_pos = geometry.split('+')
            width_height = size_pos[0].split('x')
            
            if window_name not in self.settings:
                self.settings[window_name] = {}
            
            self.settings[window_name].update({
                "width": int(width_height[0]),
                "height": int(width_height[1]),
                "x": int(size_pos[1]) if len(size_pos) > 1 else 100,
                "y": int(size_pos[2]) if len(size_pos) > 2 else 100
            })
            
            self.save_settings()
        except Exception as e:
            print(f"Fehler beim Speichern der Fenstergeometrie: {e}")
    
    def get_font_size(self):
        """Gibt aktuelle Schriftgröße zurück"""
        return self.settings.get("font", {}).get("size", 10)
    
    def save_font_size(self, size):
        """Speichert Schriftgröße"""
        if "font" not in self.settings:
            self.settings["font"] = {}
        self.settings["font"]["size"] = size
        self.save_settings()
    
    def apply_window_settings(self, window, window_name="window"):
        """Wendet gespeicherte Fenstereinstellungen an"""
        try:
            geometry = self.get_window_geometry(window_name)
            window.geometry(geometry)
        except Exception as e:
            print(f"Fehler beim Anwenden der Fenstereinstellungen: {e}")
    
    def setup_window_save_on_close(self, window, window_name="window"):
        """Richtet automatisches Speichern beim Schließen ein"""
        def on_closing():
            self.save_window_geometry(window, window_name)
            window.destroy()
        
        window.protocol("WM_DELETE_WINDOW", on_closing)

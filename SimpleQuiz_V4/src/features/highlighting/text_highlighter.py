#!/usr/bin/env python3
"""
Text-Highlighter für Signalwörter in Fragen
Ermöglicht das Markieren von wichtigen Wörtern in Fragen
"""

import tkinter as tk
from tkinter import colorchooser
from typing import List, Tuple, Dict, Any
import json


class TextHighlighter:
    """Verwaltet das Markieren von Text in einem Text-Widget"""
    
    # Standard-Highlight-Farben
    HIGHLIGHT_COLORS = {
        'yellow': '#FFFF00',      # Gelb
        'green': '#90EE90',       # Hellgrün
        'blue': '#ADD8E6',        # Hellblau
        'orange': '#FFA500',      # Orange
        'pink': '#FFB6C1',        # Rosa
        'purple': '#DDA0DD'       # Lila
    }
    
    def __init__(self, text_widget: tk.Text):
        """
        Initialisiert den TextHighlighter
        
        Args:
            text_widget: Das Text-Widget, in dem markiert werden soll
        """
        self.text_widget = text_widget
        self.current_color = 'yellow'
        self.highlights = []  # Liste von (start, end, color) Tupeln
        
        # Tags für verschiedene Farben erstellen
        for color_name, color_value in self.HIGHLIGHT_COLORS.items():
            self.text_widget.tag_config(
                f"highlight_{color_name}",
                background=color_value,
                foreground="black"
            )
        
        # Event-Bindings für Markierung
        self._setup_bindings()
    
    def _setup_bindings(self):
        """Richtet die Event-Bindings ein"""
        # Rechtsklick-Menü für Markierung
        self.context_menu = tk.Menu(self.text_widget, tearoff=0)
        self.context_menu.add_command(
            label="Markieren (Gelb)",
            command=lambda: self.highlight_selection('yellow')
        )
        self.context_menu.add_command(
            label="Markieren (Grün)",
            command=lambda: self.highlight_selection('green')
        )
        self.context_menu.add_command(
            label="Markieren (Blau)",
            command=lambda: self.highlight_selection('blue')
        )
        self.context_menu.add_command(
            label="Markieren (Orange)",
            command=lambda: self.highlight_selection('orange')
        )
        self.context_menu.add_separator()
        self.context_menu.add_command(
            label="Markierung entfernen",
            command=self.remove_highlight_at_cursor
        )
        self.context_menu.add_command(
            label="Alle Markierungen entfernen",
            command=self.clear_all_highlights
        )
        
        # Rechtsklick-Event binden
        self.text_widget.bind("<Button-3>", self._show_context_menu)
    
    def _show_context_menu(self, event):
        """Zeigt das Kontextmenü an"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
    
    def highlight_selection(self, color: str = 'yellow'):
        """
        Markiert den ausgewählten Text
        
        Args:
            color: Farbe der Markierung
        """
        try:
            # Ausgewählten Bereich abrufen
            start = self.text_widget.index(tk.SEL_FIRST)
            end = self.text_widget.index(tk.SEL_LAST)
            
            # Tag anwenden
            tag_name = f"highlight_{color}"
            self.text_widget.tag_add(tag_name, start, end)
            
            # Highlight speichern
            self.highlights.append((start, end, color))
            
            print(f"Text markiert: {start} bis {end} mit Farbe {color}")
            
        except tk.TclError:
            # Keine Auswahl vorhanden
            print("Kein Text ausgewählt")
    
    def remove_highlight_at_cursor(self):
        """Entfernt die Markierung an der Cursor-Position"""
        try:
            # Cursor-Position abrufen
            cursor_pos = self.text_widget.index(tk.INSERT)
            
            # Alle Tags an dieser Position entfernen
            for color_name in self.HIGHLIGHT_COLORS.keys():
                tag_name = f"highlight_{color_name}"
                ranges = self.text_widget.tag_ranges(tag_name)
                
                # Prüfen, ob Cursor in einem markierten Bereich liegt
                for i in range(0, len(ranges), 2):
                    start = ranges[i]
                    end = ranges[i + 1]
                    
                    if self.text_widget.compare(cursor_pos, ">=", start) and \
                       self.text_widget.compare(cursor_pos, "<=", end):
                        self.text_widget.tag_remove(tag_name, start, end)
                        
                        # Aus highlights-Liste entfernen
                        self.highlights = [
                            h for h in self.highlights 
                            if not (h[0] == str(start) and h[1] == str(end))
                        ]
                        
                        print(f"Markierung entfernt: {start} bis {end}")
                        return
            
            print("Keine Markierung an Cursor-Position gefunden")
            
        except Exception as e:
            print(f"Fehler beim Entfernen der Markierung: {e}")
    
    def clear_all_highlights(self):
        """Entfernt alle Markierungen"""
        for color_name in self.HIGHLIGHT_COLORS.keys():
            tag_name = f"highlight_{color_name}"
            self.text_widget.tag_remove(tag_name, "1.0", tk.END)
        
        self.highlights.clear()
        print("Alle Markierungen entfernt")
    
    def get_highlights_data(self) -> List[Dict[str, Any]]:
        """
        Gibt die Markierungen als serialisierbare Daten zurück
        
        Returns:
            Liste von Dictionaries mit Markierungsdaten
        """
        highlights_data = []
        
        for start, end, color in self.highlights:
            # Text-Inhalt abrufen
            text_content = self.text_widget.get(start, end)
            
            highlights_data.append({
                'start': start,
                'end': end,
                'color': color,
                'text': text_content
            })
        
        return highlights_data
    
    def apply_highlights_from_data(self, highlights_data: List[Dict[str, Any]]):
        """
        Wendet Markierungen aus gespeicherten Daten an
        
        Args:
            highlights_data: Liste von Dictionaries mit Markierungsdaten
        """
        self.clear_all_highlights()
        
        for highlight in highlights_data:
            try:
                start = highlight.get('start')
                end = highlight.get('end')
                color = highlight.get('color', 'yellow')
                text = highlight.get('text', '')
                
                # Prüfen, ob der Text noch an dieser Position ist
                current_text = self.text_widget.get(start, end)
                
                if current_text == text:
                    # Text ist identisch, Markierung anwenden
                    tag_name = f"highlight_{color}"
                    self.text_widget.tag_add(tag_name, start, end)
                    self.highlights.append((start, end, color))
                else:
                    # Text hat sich geändert, versuche Text zu finden
                    print(f"Warnung: Text hat sich geändert, Markierung wird übersprungen")
                    
            except Exception as e:
                print(f"Fehler beim Anwenden der Markierung: {e}")
    
    def search_and_highlight(self, search_text: str, color: str = 'yellow'):
        """
        Sucht nach Text und markiert alle Vorkommen
        
        Args:
            search_text: Zu suchender Text
            color: Farbe der Markierung
        """
        if not search_text:
            return
        
        # Alle vorherigen Markierungen dieser Suche entfernen
        self.clear_all_highlights()
        
        # Text im Widget suchen
        start_pos = "1.0"
        while True:
            pos = self.text_widget.search(search_text, start_pos, tk.END)
            if not pos:
                break
            
            # Ende der Übereinstimmung berechnen
            end_pos = f"{pos}+{len(search_text)}c"
            
            # Markierung anwenden
            tag_name = f"highlight_{color}"
            self.text_widget.tag_add(tag_name, pos, end_pos)
            self.highlights.append((pos, end_pos, color))
            
            # Nächste Position
            start_pos = end_pos
        
        print(f"'{search_text}' markiert: {len(self.highlights)} Vorkommen")


class HighlightManager:
    """Verwaltet Markierungen für alle Fragen"""
    
    def __init__(self, data_manager):
        """
        Initialisiert den HighlightManager
        
        Args:
            data_manager: DataManager-Instanz
        """
        self.data_manager = data_manager
        self.highlights_file = data_manager.data_file.replace('.json', '_highlights.json')
        self.highlights = {}  # question_id -> highlights_data
        self.load_highlights()
    
    def load_highlights(self):
        """Lädt gespeicherte Markierungen"""
        try:
            import os
            if os.path.exists(self.highlights_file):
                with open(self.highlights_file, 'r', encoding='utf-8') as f:
                    self.highlights = json.load(f)
                print(f"Markierungen geladen: {len(self.highlights)} Fragen")
            else:
                self.highlights = {}
        except Exception as e:
            print(f"Fehler beim Laden der Markierungen: {e}")
            self.highlights = {}
    
    def save_highlights(self):
        """Speichert Markierungen"""
        try:
            with open(self.highlights_file, 'w', encoding='utf-8') as f:
                json.dump(self.highlights, f, indent=2, ensure_ascii=False)
            print(f"Markierungen gespeichert: {len(self.highlights)} Fragen")
        except Exception as e:
            print(f"Fehler beim Speichern der Markierungen: {e}")
    
    def get_highlights(self, question_id: str) -> List[Dict[str, Any]]:
        """
        Gibt Markierungen für eine Frage zurück
        
        Args:
            question_id: ID der Frage
            
        Returns:
            Liste von Markierungsdaten
        """
        return self.highlights.get(str(question_id), [])
    
    def set_highlights(self, question_id: str, highlights_data: List[Dict[str, Any]]):
        """
        Setzt Markierungen für eine Frage
        
        Args:
            question_id: ID der Frage
            highlights_data: Liste von Markierungsdaten
        """
        if highlights_data:
            self.highlights[str(question_id)] = highlights_data
        else:
            # Leere Markierungen entfernen
            self.highlights.pop(str(question_id), None)
        
        self.save_highlights()
    
    def clear_highlights(self, question_id: str):
        """
        Löscht alle Markierungen für eine Frage
        
        Args:
            question_id: ID der Frage
        """
        self.highlights.pop(str(question_id), None)
        self.save_highlights()

"""
Highlight Controller - Verwaltet Textmarkierungen in Fragen
"""

import tkinter as tk
from typing import List, Dict, Any, Optional
import json
import os


class TextHighlighter:
    """Verwaltet das Markieren von Text in einem Text-Widget"""
    
    HIGHLIGHT_COLORS = {
        'yellow': '#FFFF00',
        'green': '#90EE90',
        'blue': '#ADD8E6',
        'orange': '#FFA500'
    }
    
    def __init__(self, text_widget: tk.Text, on_change_callback=None, on_edit_question_callback=None):
        self.text_widget = text_widget
        self.highlights = []
        self.on_change_callback = on_change_callback
        self.on_edit_question_callback = on_edit_question_callback
        
        for color_name, color_value in self.HIGHLIGHT_COLORS.items():
            self.text_widget.tag_config(
                f"highlight_{color_name}",
                background=color_value,
                foreground="black"
            )
        
        self._setup_context_menu()
    
    def _setup_context_menu(self):
        """Erstellt Rechtsklick-Menü"""
        self.context_menu = tk.Menu(self.text_widget, tearoff=0)
        self.context_menu.add_command(
            label="🟡 Gelb markieren",
            command=lambda: self.highlight_selection('yellow')
        )
        self.context_menu.add_command(
            label="🟢 Grün markieren",
            command=lambda: self.highlight_selection('green')
        )
        self.context_menu.add_command(
            label="🔵 Blau markieren",
            command=lambda: self.highlight_selection('blue')
        )
        self.context_menu.add_command(
            label="🟠 Orange markieren",
            command=lambda: self.highlight_selection('orange')
        )
        self.context_menu.add_separator()
        self.context_menu.add_command(
            label="❌ Markierung entfernen",
            command=self.remove_highlight_at_cursor
        )
        self.context_menu.add_command(
            label="🗑️ Alle Markierungen löschen",
            command=self.clear_all_highlights
        )
        self.context_menu.add_separator()
        self.context_menu.add_command(
            label="✏️ Frage bearbeiten",
            command=self._on_edit_question
        )
        
        self.text_widget.bind("<Button-3>", self._show_context_menu)
    
    def _on_edit_question(self):
        """Callback für Frage bearbeiten"""
        if self.on_edit_question_callback:
            self.on_edit_question_callback()
    
    def _show_context_menu(self, event):
        """Zeigt Kontextmenü an"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
    
    def highlight_selection(self, color: str = 'yellow'):
        """Markiert ausgewählten Text"""
        try:
            start = self.text_widget.index(tk.SEL_FIRST)
            end = self.text_widget.index(tk.SEL_LAST)
            
            tag_name = f"highlight_{color}"
            self.text_widget.tag_add(tag_name, start, end)
            
            self.highlights.append((start, end, color))
            
            if self.on_change_callback:
                self.on_change_callback()
            
        except tk.TclError:
            pass
    
    def remove_highlight_at_cursor(self):
        """Entfernt Markierung an Cursor-Position"""
        try:
            cursor_pos = self.text_widget.index(tk.INSERT)
            
            for color_name in self.HIGHLIGHT_COLORS.keys():
                tag_name = f"highlight_{color_name}"
                ranges = self.text_widget.tag_ranges(tag_name)
                
                for i in range(0, len(ranges), 2):
                    start = ranges[i]
                    end = ranges[i + 1]
                    
                    if self.text_widget.compare(cursor_pos, ">=", start) and \
                       self.text_widget.compare(cursor_pos, "<=", end):
                        self.text_widget.tag_remove(tag_name, start, end)
                        
                        self.highlights = [
                            h for h in self.highlights 
                            if not (h[0] == str(start) and h[1] == str(end))
                        ]
                        if self.on_change_callback:
                            self.on_change_callback()
                        return
                        
        except Exception as e:
            print(f"Fehler beim Entfernen: {e}")
    
    def clear_all_highlights(self):
        """Entfernt alle Markierungen"""
        for color_name in self.HIGHLIGHT_COLORS.keys():
            tag_name = f"highlight_{color_name}"
            self.text_widget.tag_remove(tag_name, "1.0", tk.END)
        
        self.highlights.clear()
        
        if self.on_change_callback:
            self.on_change_callback()
    
    def get_highlights_data(self) -> List[Dict[str, Any]]:
        """Gibt Markierungen als Daten zurück (Text + Kontext-Hash für Eindeutigkeit)"""
        import hashlib
        highlights_data = []
        
        full_text = self.text_widget.get("1.0", tk.END)
        
        for start, end, color in self.highlights:
            text_content = self.text_widget.get(start, end)
            start_offset = len(self.text_widget.get("1.0", start))
            
            # Hole Kontext: 30 Zeichen davor und danach
            context_before_start = max(0, start_offset - 30)
            context_after_end = min(len(full_text), start_offset + len(text_content) + 30)
            
            context_before = full_text[context_before_start:start_offset]
            context_after = full_text[start_offset + len(text_content):context_after_end]
            
            # Erstelle Hash aus Kontext für eindeutige Identifikation
            context_signature = hashlib.md5(
                (context_before + text_content + context_after).encode('utf-8')
            ).hexdigest()[:8]
            
            print(f"[SAVE] Text: '{text_content[:40]}', Hash: {context_signature}")
            
            highlights_data.append({
                'text': text_content,
                'color': color,
                'context_before': context_before,
                'context_after': context_after,
                'signature': context_signature
            })
        
        return highlights_data
    
    def get_all_highlights_from_tags(self) -> List[Dict[str, Any]]:
        """Sammelt ALLE Markierungen aus den Tags im Text-Widget"""
        import hashlib
        highlights_data = []
        full_text = self.text_widget.get("1.0", tk.END)
        
        # Durchlaufe alle Farben und sammle Markierungen
        for color_name in self.HIGHLIGHT_COLORS.keys():
            tag_name = f"highlight_{color_name}"
            ranges = self.text_widget.tag_ranges(tag_name)
            
            # Ranges kommen als Paare (start, end)
            for i in range(0, len(ranges), 2):
                start = ranges[i]
                end = ranges[i + 1]
                
                text_content = self.text_widget.get(start, end)
                start_offset = len(self.text_widget.get("1.0", start))
                
                # Hole Kontext
                context_before_start = max(0, start_offset - 30)
                context_after_end = min(len(full_text), start_offset + len(text_content) + 30)
                
                context_before = full_text[context_before_start:start_offset]
                context_after = full_text[start_offset + len(text_content):context_after_end]
                
                # Hash
                context_signature = hashlib.md5(
                    (context_before + text_content + context_after).encode('utf-8')
                ).hexdigest()[:8]
                
                print(f"[SAVE] Text: '{text_content[:40]}', Hash: {context_signature}")
                
                highlights_data.append({
                    'text': text_content,
                    'color': color_name,
                    'context_before': context_before,
                    'context_after': context_after,
                    'signature': context_signature
                })
        
        return highlights_data
    
    def apply_highlights_from_data(self, highlights_data: List[Dict[str, Any]]):
        """Wendet gespeicherte Markierungen an (findet Text via Kontext-Hash)"""
        import hashlib
        
        # Lösche alte Markierungen
        for color_name in self.HIGHLIGHT_COLORS.keys():
            tag_name = f"highlight_{color_name}"
            self.text_widget.tag_remove(tag_name, "1.0", tk.END)
        self.highlights.clear()
        
        full_text = self.text_widget.get("1.0", tk.END)
        print(f"[LOAD] Lade {len(highlights_data)} Markierungen")
        
        for highlight in highlights_data:
            try:
                text = highlight.get('text', '')
                color = highlight.get('color', 'yellow')
                context_before = highlight.get('context_before', '')
                context_after = highlight.get('context_after', '')
                saved_signature = highlight.get('signature', '')
                
                if not text:
                    continue
                
                print(f"[LOAD] Suche: '{text[:40]}', Hash: {saved_signature}")
                
                # Finde ALLE Vorkommen des Textes
                search_start = 0
                found = False
                
                while search_start < len(full_text):
                    pos = full_text.find(text, search_start)
                    if pos == -1:
                        break
                    
                    # Hole Kontext an dieser Position
                    actual_before_start = max(0, pos - 30)
                    actual_after_end = min(len(full_text), pos + len(text) + 30)
                    
                    actual_before = full_text[actual_before_start:pos]
                    actual_after = full_text[pos + len(text):actual_after_end]
                    
                    # Berechne Hash
                    actual_signature = hashlib.md5(
                        (actual_before + text + actual_after).encode('utf-8')
                    ).hexdigest()[:8]
                    
                    print(f"[LOAD] Vorkommen an {pos}, Hash: {actual_signature}")
                    
                    # Prüfe ob Hash übereinstimmt
                    if actual_signature == saved_signature:
                        # Perfekte Übereinstimmung - markiere hier
                        tk_pos = f"1.0+{pos}c"
                        tk_end = f"1.0+{pos + len(text)}c"
                        
                        tag_name = f"highlight_{color}"
                        self.text_widget.tag_add(tag_name, tk_pos, tk_end)
                        # NICHT zu self.highlights hinzufügen - das sind geladene, keine neuen!
                        
                        print(f"[LOAD] ✅ Markierung angewendet (Hash-Match)")
                        found = True
                        break
                    
                    search_start = pos + 1
                
                if not found:
                    print(f"[LOAD] ❌ Keine Übereinstimmung gefunden")
                    
            except Exception as e:
                print(f"[LOAD] Fehler: {e}")


class HighlightController:
    """Controller für Textmarkierungen (Speicherung erfolgt über app_mvc in config.json)"""
    
    def __init__(self):
        self.highlights = {}
        self.on_save_callback = None  # Callback für Speicherung in config.json
    
    def get_highlights(self, question_id: str) -> List[Dict[str, Any]]:
        """Gibt Markierungen für eine Frage zurück"""
        return self.highlights.get(str(question_id), [])
    
    def set_highlights(self, question_id: str, highlights_data: List[Dict[str, Any]]):
        """Setzt Markierungen für eine Frage und triggert Speicherung"""
        if highlights_data:
            self.highlights[str(question_id)] = highlights_data
        else:
            self.highlights.pop(str(question_id), None)
        
        # Trigger Speicherung über Callback (speichert in config.json)
        if self.on_save_callback:
            self.on_save_callback()
    
    def clear_highlights(self, question_id: str):
        """Löscht Markierungen für eine Frage"""
        self.highlights.pop(str(question_id), None)
        
        # Trigger Speicherung über Callback
        if self.on_save_callback:
            self.on_save_callback()

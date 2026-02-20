#!/usr/bin/env python3
"""
Feature-Integration für MD-Generator und Text-Highlighter
Enthält alle Methoden zur Integration der neuen Features in die Hauptanwendung
"""

import tkinter as tk
from tkinter import messagebox
import os


class FeatureIntegration:
    """Integriert neue Features in die SimpleQuiz-Anwendung"""
    
    def __init__(self, app):
        """
        Initialisiert die Feature-Integration
        
        Args:
            app: SimpleQuizApp-Instanz
        """
        self.app = app
    
    def init_text_highlighter(self):
        """Initialisiert den Text-Highlighter für das Frage-Widget"""
        from text_highlighter import TextHighlighter
        
        if hasattr(self.app, 'question_text'):
            self.app.text_highlighter = TextHighlighter(self.app.question_text)
            print("Text-Highlighter erfolgreich initialisiert")
        else:
            print("Warnung: question_text Widget nicht gefunden")
    
    def load_highlights_for_question(self, question_id):
        """
        Lädt und wendet Markierungen für eine Frage an
        
        Args:
            question_id: ID der Frage
        """
        if not self.app.text_highlighter or not self.app.highlight_manager:
            return
        
        try:
            # Markierungen für diese Frage abrufen
            highlights_data = self.app.highlight_manager.get_highlights(str(question_id))
            
            if highlights_data:
                # Markierungen anwenden
                self.app.text_highlighter.apply_highlights_from_data(highlights_data)
                print(f"Markierungen geladen für Frage {question_id}: {len(highlights_data)} Markierungen")
        except Exception as e:
            print(f"Fehler beim Laden der Markierungen: {e}")
    
    def save_highlights_for_question(self, question_id):
        """
        Speichert Markierungen für die aktuelle Frage
        
        Args:
            question_id: ID der Frage
        """
        if not self.app.text_highlighter or not self.app.highlight_manager:
            return
        
        try:
            # Aktuelle Markierungen abrufen
            highlights_data = self.app.text_highlighter.get_highlights_data()
            
            # Markierungen speichern
            self.app.highlight_manager.set_highlights(str(question_id), highlights_data)
            print(f"Markierungen gespeichert für Frage {question_id}: {len(highlights_data)} Markierungen")
        except Exception as e:
            print(f"Fehler beim Speichern der Markierungen: {e}")
    
    def highlight_selection(self, color='yellow'):
        """
        Markiert den ausgewählten Text
        
        Args:
            color: Farbe der Markierung
        """
        if not self.app.text_highlighter:
            messagebox.showwarning("Highlighter nicht verfügbar", 
                                  "Der Text-Highlighter ist nicht initialisiert.")
            return
        
        try:
            # Text markieren
            self.app.text_highlighter.highlight_selection(color)
            
            # Markierungen für aktuelle Frage speichern
            if self.app.questions and self.app.current_question_index < len(self.app.questions):
                question = self.app.questions[self.app.current_question_index]
                question_id = self.app._get_question_id(question)
                self.save_highlights_for_question(question_id)
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Markieren: {e}")
    
    def remove_highlight(self):
        """Entfernt die Markierung an der Cursor-Position"""
        if not self.app.text_highlighter:
            return
        
        try:
            self.app.text_highlighter.remove_highlight_at_cursor()
            
            # Markierungen für aktuelle Frage speichern
            if self.app.questions and self.app.current_question_index < len(self.app.questions):
                question = self.app.questions[self.app.current_question_index]
                question_id = self.app._get_question_id(question)
                self.save_highlights_for_question(question_id)
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Entfernen der Markierung: {e}")
    
    def clear_all_highlights(self):
        """Entfernt alle Markierungen"""
        if not self.app.text_highlighter:
            return
        
        result = messagebox.askyesno("Alle Markierungen löschen", 
                                     "Möchten Sie wirklich alle Markierungen für diese Frage löschen?")
        if not result:
            return
        
        try:
            self.app.text_highlighter.clear_all_highlights()
            
            # Markierungen für aktuelle Frage löschen
            if self.app.questions and self.app.current_question_index < len(self.app.questions):
                question = self.app.questions[self.app.current_question_index]
                question_id = self.app._get_question_id(question)
                self.app.highlight_manager.clear_highlights(str(question_id))
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Löschen der Markierungen: {e}")
    
    def update_wrong_answers_md(self):
        """Aktualisiert die MD-Datei mit falsch beantworteten Fragen"""
        if not self.app.md_generator:
            messagebox.showerror("Fehler", "MD-Generator nicht verfügbar")
            return
        
        try:
            # MD-Datei aktualisieren
            success = self.app.md_generator.update_md_file(
                self.app.statistics_manager,
                self.app.data_manager
            )
            
            if success:
                md_path = self.app.md_generator.get_md_filepath()
                
                # Erfolgsmeldung mit Option zum Öffnen
                result = messagebox.askyesno(
                    "MD-Datei erstellt",
                    f"Die MD-Datei wurde erfolgreich erstellt:\n\n{md_path}\n\n"
                    "Möchten Sie die Datei jetzt öffnen?"
                )
                
                if result:
                    self.open_md_file(md_path)
            else:
                messagebox.showerror("Fehler", "Fehler beim Erstellen der MD-Datei")
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Aktualisieren der MD-Datei: {e}")
    
    def open_md_file(self, filepath):
        """
        Öffnet die MD-Datei im Standard-Editor
        
        Args:
            filepath: Pfad zur MD-Datei
        """
        try:
            os.startfile(filepath)
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Öffnen der Datei: {e}")
    
    def auto_update_md_on_answer(self):
        """Aktualisiert die MD-Datei automatisch nach einer Antwort"""
        # Diese Methode kann nach jeder Antwort aufgerufen werden
        # um die MD-Datei automatisch zu aktualisieren
        try:
            self.app.md_generator.update_md_file(
                self.app.statistics_manager,
                self.app.data_manager
            )
            print("MD-Datei automatisch aktualisiert")
        except Exception as e:
            print(f"Fehler beim automatischen Aktualisieren der MD-Datei: {e}")

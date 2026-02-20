import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from settings_manager import SettingsManager
from resource_path import get_resource_path, get_readable_data_path, get_writable_data_path
import re

class GlossaryWindow:
    """Glossar-Fenster mit Suchfunktionalität"""
    
    def __init__(self, parent):
        self.parent = parent
        self.glossary_data = {}
        self.filtered_data = {}
        
        # Settings Manager für Glossar-Fenster
        self.settings_manager = SettingsManager()
        
        # Fenster erstellen
        self.window = tk.Toplevel(parent)
        self.window.title("Glossar")
        self.window.transient(parent)
        # grab_set() entfernt - ermöglicht parallele Nutzung beider Fenster
        
        # Optional: Glossar immer im Vordergrund (aber nicht modal)
        # self.window.attributes('-topmost', True)  # Auskommentiert - kann bei Bedarf aktiviert werden
        
        # Gespeicherte Fenstereinstellungen anwenden
        self.settings_manager.apply_window_settings(self.window, "glossary_window")
        
        # Automatisches Speichern beim Schließen einrichten
        self.settings_manager.setup_window_save_on_close(self.window, "glossary_window")
        
        # Glossar beim Schließen automatisch speichern
        self.window.protocol("WM_DELETE_WINDOW", self._on_window_close)
        
        # Icon vom Hauptfenster übernehmen (falls vorhanden)
        try:
            self.window.iconbitmap(parent.iconbitmap())
        except:
            pass
        
        self._create_ui()
        self._load_default_glossary()
        
    def _create_ui(self):
        """Erstellt die Benutzeroberfläche des Glossar-Fensters"""
        # Hauptframe
        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Info-Label für parallele Nutzung
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(0, 5))
        
        info_label = ttk.Label(
            info_frame, 
            text="💡 Tipp: Dieses Fenster kann parallel zum Quiz verwendet werden!",
            font=("Arial", 9),
            foreground="blue"
        )
        info_label.pack(anchor=tk.W)
        
        # Toolbar
        toolbar_frame = ttk.Frame(main_frame)
        toolbar_frame.pack(fill=tk.X, pady=(5, 10))
        
        # Datei laden Button
        ttk.Button(
            toolbar_frame, 
            text="Glossar-Datei laden", 
            command=self._load_glossary_file
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # Glossar speichern Button
        ttk.Button(
            toolbar_frame, 
            text="Glossar speichern", 
            command=self._save_glossary_file
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # Neuen Begriff hinzufügen Button
        ttk.Button(
            toolbar_frame, 
            text="Begriff hinzufügen", 
            command=self._add_term_dialog
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # Suchbereich
        search_frame = ttk.LabelFrame(main_frame, text="Suche")
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        search_inner_frame = ttk.Frame(search_frame)
        search_inner_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(search_inner_frame, text="Suchbegriff:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self._on_search_change)
        
        search_entry = ttk.Entry(search_inner_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.focus()
        
        # Such-Optionen
        self.search_in_definitions = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            search_inner_frame, 
            text="In Definitionen suchen", 
            variable=self.search_in_definitions,
            command=self._on_search_change
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # Suche zurücksetzen Button
        ttk.Button(
            search_inner_frame, 
            text="Zurücksetzen", 
            command=self._reset_search
        ).pack(side=tk.LEFT)
        
        # Hauptbereich mit Begriffsliste und Definition
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Linke Seite: Begriffsliste
        left_frame = ttk.LabelFrame(content_frame, text="Begriffe")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Listbox für Begriffe
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.terms_listbox = tk.Listbox(list_frame, font=("Segoe UI", 10))
        self.terms_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.terms_listbox.bind('<<ListboxSelect>>', self._on_term_select)
        self.terms_listbox.bind('<Double-1>', self._edit_term_dialog)
        
        # Scrollbar für Begriffsliste
        terms_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.terms_listbox.yview)
        terms_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.terms_listbox.config(yscrollcommand=terms_scrollbar.set)
        
        # Buttons für Begriffsverwaltung
        terms_btn_frame = ttk.Frame(left_frame)
        terms_btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Button(
            terms_btn_frame, 
            text="Bearbeiten", 
            command=self._edit_term_dialog
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            terms_btn_frame, 
            text="Löschen", 
            command=self._delete_term
        ).pack(side=tk.LEFT)
        
        # Rechte Seite: Definition
        right_frame = ttk.LabelFrame(content_frame, text="Definition")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Text-Widget für Definition
        definition_frame = ttk.Frame(right_frame)
        definition_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.definition_text = tk.Text(
            definition_frame, 
            wrap=tk.WORD, 
            font=("Segoe UI", 11),
            state=tk.DISABLED
        )
        self.definition_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Scrollbar für Definition
        def_scrollbar = ttk.Scrollbar(definition_frame, orient=tk.VERTICAL, command=self.definition_text.yview)
        def_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.definition_text.config(yscrollcommand=def_scrollbar.set)
        
        # Statusleiste
        self.status_label = ttk.Label(main_frame, text="Bereit")
        self.status_label.pack(fill=tk.X, pady=(10, 0))
        
    def _load_default_glossary(self):
        """Lädt ein Standard-Glossar oder eine vorhandene Glossar-Datei"""
        # Zuerst versuchen, beschreibbares Glossar zu laden
        default_file = get_readable_data_path("glossary.json")
        if os.path.exists(default_file):
            try:
                with open(default_file, 'r', encoding='utf-8') as f:
                    self.glossary_data = json.load(f)
                self._update_terms_list()
                self.status_label.config(text=f"Glossar geladen: {len(self.glossary_data)} Begriffe")
                return
            except Exception as e:
                self.status_label.config(text=f"Fehler beim Laden der Standard-Glossar-Datei: {str(e)}")
        
        # Versuchen, Glossar.md zu laden
        md_file = get_resource_path("data/Glossar.md")
        print(f"Suche Glossar.md unter: {md_file}")
        print(f"Datei existiert: {os.path.exists(md_file)}")
        
        if os.path.exists(md_file):
            try:
                print("Versuche Glossar.md zu laden...")
                self.glossary_data = {}
                self._parse_markdown_glossary(md_file)
                print(f"Nach Parsing: {len(self.glossary_data)} Begriffe geladen")
                
                if len(self.glossary_data) > 0:
                    self._update_terms_list()
                    self.status_label.config(text=f"Glossar geladen: {len(self.glossary_data)} Begriffe")
                    # Automatisch speichern für zukünftige Verwendung
                    self._save_glossary_automatically()
                    print("Glossar erfolgreich geladen und gespeichert")
                    return
                else:
                    print("Keine Begriffe aus Glossar.md extrahiert")
            except Exception as e:
                print(f"Fehler beim Laden des Glossars: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("Glossar.md nicht gefunden")
        
        # Versuchen, Glossar-Daten aus der Glossar-Integration zu holen
        if hasattr(self, 'parent') and hasattr(self.parent, 'glossary_integration'):
            try:
                if self.parent.glossary_integration and hasattr(self.parent.glossary_integration, 'glossary_data'):
                    integration_data = self.parent.glossary_integration.glossary_data
                    if integration_data and len(integration_data) > 0:
                        print(f"Glossar-Daten aus Integration übernommen: {len(integration_data)} Begriffe")
                        self.glossary_data = integration_data.copy()
                        self._update_terms_list()
                        self.status_label.config(text=f"Glossar aus Integration geladen: {len(self.glossary_data)} Begriffe")
                        # Automatisch speichern für zukünftige Verwendung
                        self._save_glossary_automatically()
                        return
            except Exception as e:
                print(f"Fehler beim Laden aus Glossar-Integration: {e}")
        
        # Fallback: Beispiel-Glossar erstellen
        if not hasattr(self, 'glossary_data') or not self.glossary_data:
            # Beispiel-Glossar erstellen
            self.glossary_data = {
                "API": "Application Programming Interface - Eine Schnittstelle, die es verschiedenen Softwareanwendungen ermöglicht, miteinander zu kommunizieren.",
                "CPU": "Central Processing Unit - Der Hauptprozessor eines Computers, der die meisten Berechnungen durchführt.",
                "RAM": "Random Access Memory - Der Arbeitsspeicher eines Computers, der temporär Daten und Programme speichert.",
                "SSD": "Solid State Drive - Ein Speichermedium ohne bewegliche Teile, das schneller als herkömmliche Festplatten ist.",
                "URL": "Uniform Resource Locator - Eine Webadresse, die den Standort einer Ressource im Internet angibt."
            }
            self._update_terms_list()
            self.status_label.config(text="Standard-Glossar geladen")
    
    def _load_glossary_file(self):
        """Lädt eine Glossar-Datei mit Option zum Ersetzen oder Ergänzen"""
        file_path = filedialog.askopenfilename(
            title="Glossar-Datei auswählen",
            filetypes=[
                ("JSON-Dateien", "*.json"),
                ("Text-Dateien", "*.txt"),
                ("Markdown-Dateien", "*.md"),
                ("Alle Dateien", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        # Wenn bereits ein Glossar geladen ist, frage nach Ersetzen oder Ergänzen
        load_mode = "replace"  # Standard: Ersetzen
        if self.glossary_data:
            # Dialog erstellen
            dialog = tk.Toplevel(self.window)
            dialog.title("Glossar laden")
            dialog.transient(self.window)
            dialog.grab_set()
            
            # Dialog zentrieren
            dialog.geometry("400x180")
            dialog.resizable(False, False)
            
            # Inhalt
            ttk.Label(
                dialog, 
                text=f"Es ist bereits ein Glossar mit {len(self.glossary_data)} Begriffen geladen.",
                wraplength=350
            ).pack(pady=(20, 10))
            
            ttk.Label(
                dialog,
                text="Wie möchten Sie das neue Glossar laden?",
                font=("Arial", 10, "bold")
            ).pack(pady=(0, 20))
            
            # Buttons
            button_frame = ttk.Frame(dialog)
            button_frame.pack(pady=10)
            
            result = {"mode": None}
            
            def choose_replace():
                result["mode"] = "replace"
                dialog.destroy()
            
            def choose_merge():
                result["mode"] = "merge"
                dialog.destroy()
            
            def choose_cancel():
                result["mode"] = "cancel"
                dialog.destroy()
            
            ttk.Button(
                button_frame,
                text="Ersetzen (alte Begriffe löschen)",
                command=choose_replace,
                width=30
            ).pack(pady=5)
            
            ttk.Button(
                button_frame,
                text="Ergänzen (neue Begriffe hinzufügen)",
                command=choose_merge,
                width=30
            ).pack(pady=5)
            
            ttk.Button(
                button_frame,
                text="Abbrechen",
                command=choose_cancel,
                width=30
            ).pack(pady=5)
            
            # Warten auf Benutzer-Auswahl
            dialog.wait_window()
            
            if result["mode"] == "cancel" or result["mode"] is None:
                return
            
            load_mode = result["mode"]
            
        try:
            new_data = {}
            
            if file_path.endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        new_data = data
                    else:
                        messagebox.showerror("Fehler", "Die JSON-Datei muss ein Objekt mit Begriff-Definition-Paaren enthalten.")
                        return
            elif file_path.endswith('.txt'):
                # Einfaches Textformat: Begriff: Definition (eine Zeile pro Begriff)
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line_num, line in enumerate(f, 1):
                        line = line.strip()
                        if line and ':' in line:
                            parts = line.split(':', 1)
                            if len(parts) == 2:
                                term = parts[0].strip()
                                definition = parts[1].strip()
                                new_data[term] = definition
                        elif line:
                            messagebox.showwarning(
                                "Format-Warnung", 
                                f"Zeile {line_num} konnte nicht verarbeitet werden: {line[:50]}..."
                            )
            elif file_path.endswith('.md'):
                # Markdown-Format: Tabellen-Format parsen
                new_data = self._parse_markdown_glossary_to_dict(file_path)
            
            # Je nach Modus: Ersetzen oder Ergänzen
            if load_mode == "replace":
                self.glossary_data = new_data
                action_text = "ersetzt"
            else:  # merge
                old_count = len(self.glossary_data)
                # Neue Begriffe hinzufügen (überschreibt bei Duplikaten)
                self.glossary_data.update(new_data)
                new_count = len(self.glossary_data)
                added_count = new_count - old_count
                action_text = f"ergänzt ({added_count} neue Begriffe)"
            
            self._update_terms_list()
            self._reset_search()
            
            # Debug-Ausgabe
            print(f"Glossar geladen: {len(self.glossary_data)} Begriffe aus {file_path}")
            if len(self.glossary_data) > 0:
                sample_terms = list(self.glossary_data.keys())[:5]
                print(f"Beispiel-Begriffe: {sample_terms}")
            
            # Automatisch speichern für zukünftige Verwendung
            self._save_glossary_automatically()
            
            self.status_label.config(text=f"Glossar {action_text}: {len(self.glossary_data)} Begriffe gesamt")
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Laden der Datei:\n{str(e)}")
            self.status_label.config(text="Fehler beim Laden der Datei")
    
    def _save_glossary_file(self):
        """Speichert das aktuelle Glossar in eine Datei"""
        if not self.glossary_data:
            messagebox.showinfo("Info", "Kein Glossar zum Speichern vorhanden.")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Glossar speichern",
            defaultextension=".json",
            filetypes=[
                ("JSON-Dateien", "*.json"),
                ("Text-Dateien", "*.txt"),
                ("Alle Dateien", "*.*")
            ]
        )
        
        if not file_path:
            return
            
        try:
            if file_path.endswith('.json'):
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.glossary_data, f, ensure_ascii=False, indent=2, sort_keys=True)
            elif file_path.endswith('.txt'):
                with open(file_path, 'w', encoding='utf-8') as f:
                    for term in sorted(self.glossary_data.keys()):
                        f.write(f"{term}: {self.glossary_data[term]}\n")
            
            self.status_label.config(text=f"Glossar gespeichert: {os.path.basename(file_path)}")
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Speichern:\n{str(e)}")
            self.status_label.config(text="Fehler beim Speichern")
    
    def _save_glossary_automatically(self):
        """Speichert das Glossar automatisch in den beschreibbaren Bereich"""
        print(f"_save_glossary_automatically aufgerufen. Glossar-Daten: {len(self.glossary_data) if self.glossary_data else 0} Begriffe")
        
        if not self.glossary_data:
            print("Keine Glossar-Daten zum Speichern vorhanden")
            return
            
        try:
            auto_save_path = get_writable_data_path("glossary.json")
            print(f"Speichere Glossar nach: {auto_save_path}")
            
            with open(auto_save_path, 'w', encoding='utf-8') as f:
                json.dump(self.glossary_data, f, ensure_ascii=False, indent=2, sort_keys=True)
            print(f"Glossar automatisch gespeichert: {auto_save_path}")
            
            # Überprüfen, ob die Datei wirklich erstellt wurde
            if os.path.exists(auto_save_path):
                file_size = os.path.getsize(auto_save_path)
                print(f"Gespeicherte Datei existiert und ist {file_size} Bytes groß")
            else:
                print("WARNUNG: Gespeicherte Datei existiert nicht!")
                
        except Exception as e:
            print(f"Fehler beim automatischen Speichern des Glossars: {e}")
            import traceback
            traceback.print_exc()
    
    def _on_window_close(self):
        """Wird beim Schließen des Glossar-Fensters aufgerufen"""
        # Glossar automatisch speichern
        self._save_glossary_automatically()
        
        # Fenster schließen
        self.window.destroy()
    
    def _update_terms_list(self, data=None):
        """Aktualisiert die Begriffsliste"""
        if data is None:
            data = self.glossary_data
            
        self.terms_listbox.delete(0, tk.END)
        
        # Begriffe alphabetisch sortieren
        sorted_terms = sorted(data.keys(), key=str.lower)
        
        for term in sorted_terms:
            self.terms_listbox.insert(tk.END, term)
    
    def _on_search_change(self, *args):
        """Wird aufgerufen, wenn sich der Suchtext ändert"""
        search_text = self.search_var.get().strip().lower()
        
        if not search_text:
            self.filtered_data = self.glossary_data.copy()
        else:
            self.filtered_data = {}
            
            for term, definition in self.glossary_data.items():
                # Suche im Begriff
                if search_text in term.lower():
                    self.filtered_data[term] = definition
                # Suche in der Definition (wenn aktiviert)
                elif self.search_in_definitions.get() and search_text in definition.lower():
                    self.filtered_data[term] = definition
        
        self._update_terms_list(self.filtered_data)
        
        # Status aktualisieren
        if search_text:
            count = len(self.filtered_data)
            self.status_label.config(text=f"Suchergebnisse: {count} von {len(self.glossary_data)} Begriffen")
        else:
            self.status_label.config(text=f"Alle Begriffe: {len(self.glossary_data)}")
    
    def _reset_search(self):
        """Setzt die Suche zurück"""
        self.search_var.set("")
        self.filtered_data = self.glossary_data.copy()
        self._update_terms_list()
        self.definition_text.config(state=tk.NORMAL)
        self.definition_text.delete(1.0, tk.END)
        self.definition_text.config(state=tk.DISABLED)
        self.status_label.config(text=f"Alle Begriffe: {len(self.glossary_data)}")
    
    def _on_term_select(self, event):
        """Wird aufgerufen, wenn ein Begriff ausgewählt wird"""
        selection = self.terms_listbox.curselection()
        if not selection:
            return
            
        term = self.terms_listbox.get(selection[0])
        definition = self.glossary_data.get(term, "Definition nicht gefunden.")
        
        # Definition anzeigen
        self.definition_text.config(state=tk.NORMAL)
        self.definition_text.delete(1.0, tk.END)
        self.definition_text.insert(1.0, f"{term}\n\n{definition}")
        self.definition_text.config(state=tk.DISABLED)
    
    def _add_term_dialog(self):
        """Öffnet einen Dialog zum Hinzufügen eines neuen Begriffs"""
        self._term_dialog("Neuen Begriff hinzufügen")
    
    def _edit_term_dialog(self, event=None):
        """Öffnet einen Dialog zum Bearbeiten des ausgewählten Begriffs"""
        selection = self.terms_listbox.curselection()
        if not selection:
            messagebox.showinfo("Info", "Bitte wählen Sie einen Begriff zum Bearbeiten aus.")
            return
            
        term = self.terms_listbox.get(selection[0])
        self._term_dialog("Begriff bearbeiten", term, self.glossary_data[term])
    
    def _term_dialog(self, title, term="", definition=""):
        """Universeller Dialog für das Hinzufügen/Bearbeiten von Begriffen"""
        dialog = tk.Toplevel(self.window)
        dialog.title(title)
        dialog.geometry("900x700")
        dialog.transient(self.window)
        dialog.grab_set()
        
        # Begriff-Eingabe
        ttk.Label(dialog, text="Begriff:").pack(anchor=tk.W, padx=10, pady=(10, 5))
        term_var = tk.StringVar(value=term)
        term_entry = ttk.Entry(dialog, textvariable=term_var, width=60)
        term_entry.pack(fill=tk.X, padx=10, pady=(0, 10))
        term_entry.focus()
        
        # Definition-Eingabe
        ttk.Label(dialog, text="Definition:").pack(anchor=tk.W, padx=10, pady=(0, 5))
        
        text_frame = ttk.Frame(dialog)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        definition_text = tk.Text(text_frame, wrap=tk.WORD, height=10)
        definition_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        definition_text.insert(1.0, definition)
        
        text_scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=definition_text.yview)
        text_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        definition_text.config(yscrollcommand=text_scrollbar.set)
        
        # Buttons
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        def save_term():
            new_term = term_var.get().strip()
            new_definition = definition_text.get(1.0, tk.END).strip()
            
            if not new_term:
                messagebox.showerror("Fehler", "Bitte geben Sie einen Begriff ein.")
                return
                
            if not new_definition:
                messagebox.showerror("Fehler", "Bitte geben Sie eine Definition ein.")
                return
            
            # Wenn der Begriff geändert wurde, den alten löschen
            if term and term != new_term and term in self.glossary_data:
                del self.glossary_data[term]
            
            self.glossary_data[new_term] = new_definition
            self._update_terms_list()
            self._on_search_change()  # Suche aktualisieren
            
            # Automatisch speichern
            self._save_glossary_automatically()
            
            dialog.destroy()
            self.status_label.config(text=f"Begriff '{new_term}' gespeichert")
        
        ttk.Button(btn_frame, text="Speichern", command=save_term).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(btn_frame, text="Abbrechen", command=dialog.destroy).pack(side=tk.RIGHT)
        
        # Enter-Taste für Speichern (nur wenn Fokus nicht im Text-Widget ist)
        def on_enter(event):
            if event.widget != definition_text:
                save_term()
        
        dialog.bind('<Return>', on_enter)
    
    def _delete_term(self):
        """Löscht den ausgewählten Begriff"""
        selection = self.terms_listbox.curselection()
        if not selection:
            messagebox.showinfo("Info", "Bitte wählen Sie einen Begriff zum Löschen aus.")
            return
            
        term = self.terms_listbox.get(selection[0])
        
        if messagebox.askyesno("Bestätigung", f"Möchten Sie den Begriff '{term}' wirklich löschen?"):
            del self.glossary_data[term]
            self._update_terms_list()
            self._on_search_change()  # Suche aktualisieren
            
            # Definition-Bereich leeren
            self.definition_text.config(state=tk.NORMAL)
            self.definition_text.delete(1.0, tk.END)
            self.definition_text.config(state=tk.DISABLED)
            
            self.status_label.config(text=f"Begriff '{term}' gelöscht")
    
    def _parse_markdown_glossary_to_dict(self, file_path):
        """Parst eine Markdown-Glossar-Datei im Tabellenformat und gibt ein Dictionary zurück"""
        result = {}
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Zeilen aufteilen
            lines = content.split('\n')
            
            for line in lines:
                line = line.strip()
                
                # Tabellenzeilen erkennen (beginnen mit |)
                if line.startswith('|') and line.endswith('|') and '|' in line[1:-1]:
                    # Pipe-Zeichen aufteilen
                    parts = [part.strip() for part in line.split('|')]
                    
                    # Leere Teile am Anfang und Ende entfernen
                    parts = [part for part in parts if part]
                    
                    # Überspringen von Header-Trennzeilen (enthalten nur -, :, |)
                    if len(parts) >= 2 and not all(c in '-:|' for c in ''.join(parts)):
                        term = parts[0].strip()
                        definition = parts[1].strip() if len(parts) > 1 else ""
                        
                        # Nur hinzufügen, wenn beide Felder Inhalt haben
                        if term and definition and term not in ['', '---']:
                            result[term] = definition
                            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Parsen der Markdown-Datei:\n{str(e)}")
        
        return result
    
    def _parse_markdown_glossary(self, file_path):
        """Parst eine Markdown-Glossar-Datei im Tabellenformat (Legacy-Methode)"""
        data = self._parse_markdown_glossary_to_dict(file_path)
        self.glossary_data.update(data)
    
    def _load_default_glossary(self):
        """Lädt ein Standard-Glossar oder eine vorhandene Glossar-Datei"""
        # Zuerst nach automatisch gespeichertem Glossar suchen (PRIORITÄT 1)
        auto_save_path = get_writable_data_path("glossary.json")
        if os.path.exists(auto_save_path):
            try:
                with open(auto_save_path, 'r', encoding='utf-8') as f:
                    self.glossary_data = json.load(f)
                self._update_terms_list()
                self.status_label.config(text=f"Gespeichertes Glossar geladen: {len(self.glossary_data)} Begriffe")
                print(f"Glossar automatisch geladen von: {auto_save_path}")
                return
            except Exception as e:
                print(f"Fehler beim Laden des gespeicherten Glossars: {str(e)}")
                self.status_label.config(text=f"Fehler beim Laden des gespeicherten Glossars: {str(e)}")
        
        # Dann nach Glossar.md suchen (PRIORITÄT 2)
        glossary_path = os.path.join("data", "Glossar.md")
        if os.path.exists(glossary_path):
            try:
                self.glossary_data = {}
                self._parse_markdown_glossary(glossary_path)
                self._update_terms_list()
                self.status_label.config(text=f"Glossar geladen: {len(self.glossary_data)} Begriffe")
                return
            except Exception as e:
                self.status_label.config(text=f"Fehler beim Laden des Glossars: {str(e)}")
        
        # Dann nach Standard-JSON suchen (PRIORITÄT 3)
        default_file = "glossary.json"
        if os.path.exists(default_file):
            try:
                with open(default_file, 'r', encoding='utf-8') as f:
                    self.glossary_data = json.load(f)
                self._update_terms_list()
                self.status_label.config(text=f"Glossar geladen: {len(self.glossary_data)} Begriffe")
                return
            except Exception as e:
                self.status_label.config(text=f"Fehler beim Laden der Standard-Glossar-Datei: {str(e)}")
        
        # Fallback: Beispiel-Glossar erstellen (PRIORITÄT 4)
        self.glossary_data = {
            "API": "Application Programming Interface - Eine Schnittstelle, die es verschiedenen Softwareanwendungen ermöglicht, miteinander zu kommunizieren.",
            "CPU": "Central Processing Unit - Der Hauptprozessor eines Computers, der die meisten Berechnungen durchführt.",
            "RAM": "Random Access Memory - Der Arbeitsspeicher eines Computers, der temporär Daten und Programme speichert.",
            "SSD": "Solid State Drive - Ein Speichermedium ohne bewegliche Teile, das schneller als herkömmliche Festplatten ist.",
            "URL": "Uniform Resource Locator - Eine Webadresse, die den Standort einer Ressource im Internet angibt."
        }
        self._update_terms_list()
        self.status_label.config(text="Standard-Glossar geladen")

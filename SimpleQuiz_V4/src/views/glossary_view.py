"""
Glossar-Ansicht für allgemeine Begriffe
Ermöglicht Nachschlagen und Hinzufügen von Begriffen
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os


class GlossaryView(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        # Übernehme Theme und Schriftgröße vom Parent
        self.theme = parent.theme if hasattr(parent, 'theme') else None
        self.font_size = getattr(parent, 'font_size', 10)
        
        self.title("Glossar")
        self.geometry("900x700")
        self.configure(bg=self.theme.colors['bg_primary'] if self.theme else '#1a1a2e')
        
        import sys
        if getattr(sys, 'frozen', False):
            self.glossary_file = os.path.join(os.path.dirname(sys.executable), 'data', 'Glossar.md')
        else:
            self.glossary_file = os.path.join('data', 'Glossar.md')
        self.current_file_path = self.glossary_file
        self.glossary_data = {}
        
        self._load_glossary()
        self._create_widgets()
        self._populate_list()
        
        # Zentriere Fenster
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.winfo_screenheight() // 2) - (700 // 2)
        self.geometry(f"900x700+{x}+{y}")
    
    def _load_glossary(self):
        """Lade Glossar aus Markdown-Datei"""
        try:
            with open(self.glossary_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse Markdown-Tabelle
            lines = content.split('\n')
            for line in lines:
                if line.strip().startswith('|') and not line.strip().startswith('|---'):
                    parts = [p.strip() for p in line.split('|')]
                    if len(parts) >= 3 and parts[1] and parts[2]:
                        term = parts[1]
                        definition = parts[2]
                        if term and definition and term != '   ':
                            self.glossary_data[term] = definition
        except Exception as e:
            messagebox.showerror("Fehler", f"Glossar konnte nicht geladen werden: {e}")
    
    def _create_widgets(self):
        """Erstelle UI-Komponenten"""
        # Theme-Farben
        bg_primary = self.theme.colors['bg_primary'] if self.theme else '#1a1a2e'
        bg_secondary = self.theme.colors['bg_secondary'] if self.theme else '#16213e'
        text_primary = self.theme.colors['text_primary'] if self.theme else '#ffffff'
        accent_primary = self.theme.colors['accent_primary'] if self.theme else '#00d9ff'
        
        # Header
        header_frame = tk.Frame(self, bg=bg_secondary, height=60)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="📚 Glossar",
            font=('Segoe UI', 18, 'bold'),
            bg=bg_secondary,
            fg=accent_primary
        )
        title_label.pack(pady=15)
        
        # Suchbereich
        search_frame = tk.Frame(self, bg=bg_primary)
        search_frame.pack(fill='x', padx=20, pady=10)
        
        search_label = tk.Label(
            search_frame,
            text="Suche:",
            font=('Segoe UI', self.font_size),
            bg=bg_primary,
            fg=text_primary
        )
        search_label.pack(side='left', padx=(0, 10))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self._on_search)
        
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=('Segoe UI', self.font_size),
            bg=bg_secondary,
            fg=text_primary,
            insertbackground=accent_primary,
            relief='flat',
            bd=5
        )
        search_entry.pack(side='left', fill='x', expand=True)
        
        # Button-Frame
        button_frame = tk.Frame(self, bg=bg_primary)
        button_frame.pack(fill='x', padx=20, pady=5)
        
        # Datei laden Button
        load_file_button = tk.Button(
            button_frame,
            text="📂 MD-Datei auswählen",
            command=self._select_glossary_file,
            font=('Segoe UI', 10, 'bold'),
            bg='#4CAF50',
            fg='#ffffff',
            activebackground='#45a049',
            activeforeground='#ffffff',
            relief='flat',
            cursor='hand2',
            padx=15,
            pady=8
        )
        load_file_button.pack(side='left', padx=(0, 10))
        
        add_button = tk.Button(
            button_frame,
            text="➕ Neuen Begriff hinzufügen",
            command=self._add_term,
            font=('Segoe UI', 10, 'bold'),
            bg='#00d9ff',
            fg='#1a1a2e',
            activebackground='#00b8d4',
            activeforeground='#1a1a2e',
            relief='flat',
            cursor='hand2',
            padx=15,
            pady=8
        )
        add_button.pack(side='left')
        
        delete_button = tk.Button(
            button_frame,
            text="🗑️ Begriff löschen",
            command=self._delete_term,
            font=('Segoe UI', 10, 'bold'),
            bg='#e74c3c',
            fg='#ffffff',
            activebackground='#c0392b',
            activeforeground='#ffffff',
            relief='flat',
            cursor='hand2',
            padx=15,
            pady=8
        )
        delete_button.pack(side='left', padx=10)
        
        refresh_button = tk.Button(
            button_frame,
            text="🔄 Aktualisieren",
            command=self._refresh,
            font=('Segoe UI', 10),
            bg='#16213e',
            fg='#ffffff',
            activebackground='#0f3460',
            activeforeground='#ffffff',
            relief='flat',
            cursor='hand2',
            padx=15,
            pady=8
        )
        refresh_button.pack(side='left', padx=10)
        
        # Dateipfad-Anzeige
        file_info_frame = tk.Frame(self, bg=bg_primary)
        file_info_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        file_label = tk.Label(
            file_info_frame,
            text="Aktuelle Datei:",
            font=('Segoe UI', 9),
            bg=bg_primary,
            fg=text_primary
        )
        file_label.pack(side='left', padx=(0, 5))
        
        self.file_path_label = tk.Label(
            file_info_frame,
            text=self.current_file_path,
            font=('Segoe UI', 9, 'italic'),
            bg=bg_primary,
            fg='#888888',
            anchor='w'
        )
        self.file_path_label.pack(side='left', fill='x', expand=True)
        
        # Hauptbereich mit Liste und Definition
        main_frame = tk.Frame(self, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Linke Seite: Begriffsliste
        list_frame = tk.Frame(main_frame, bg='#16213e')
        list_frame.pack(side='left', fill='both', expand=True)
        
        list_label = tk.Label(
            list_frame,
            text="Begriffe",
            font=('Segoe UI', 12, 'bold'),
            bg='#16213e',
            fg='#00d9ff'
        )
        list_label.pack(pady=10)
        
        # Listbox mit Scrollbar
        list_scroll_frame = tk.Frame(list_frame, bg='#16213e')
        list_scroll_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        scrollbar = tk.Scrollbar(list_scroll_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.term_listbox = tk.Listbox(
            list_scroll_frame,
            yscrollcommand=scrollbar.set,
            font=('Consolas', 10),
            bg='#0f3460',
            fg='#ffffff',
            selectbackground='#00d9ff',
            selectforeground='#1a1a2e',
            relief='flat',
            bd=0,
            highlightthickness=0
        )
        self.term_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.term_listbox.yview)
        
        self.term_listbox.bind('<<ListboxSelect>>', self._on_select)
        
        # Rechte Seite: Definition
        definition_frame = tk.Frame(main_frame, bg='#16213e')
        definition_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        definition_label = tk.Label(
            definition_frame,
            text="Definition",
            font=('Segoe UI', 12, 'bold'),
            bg='#16213e',
            fg='#00d9ff'
        )
        definition_label.pack(pady=10)
        
        # Text-Widget für Definition
        text_scroll_frame = tk.Frame(definition_frame, bg='#16213e')
        text_scroll_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        text_scrollbar = tk.Scrollbar(text_scroll_frame)
        text_scrollbar.pack(side='right', fill='y')
        
        self.definition_text = tk.Text(
            text_scroll_frame,
            yscrollcommand=text_scrollbar.set,
            font=('Segoe UI', 10),
            bg='#0f3460',
            fg='#ffffff',
            relief='flat',
            bd=0,
            wrap='word',
            padx=10,
            pady=10
        )
        self.definition_text.pack(side='left', fill='both', expand=True)
        text_scrollbar.config(command=self.definition_text.yview)
        
        # Status-Label
        self.status_label = tk.Label(
            self,
            text=f"Gesamt: {len(self.glossary_data)} Begriffe",
            font=('Segoe UI', 9),
            bg='#1a1a2e',
            fg='#888888'
        )
        self.status_label.pack(pady=5)
    
    def _populate_list(self, filter_text=''):
        """Fülle Begriffsliste"""
        self.term_listbox.delete(0, tk.END)
        
        # Sortiere Begriffe alphabetisch
        sorted_terms = sorted(self.glossary_data.keys(), key=str.lower)
        
        # Filtere wenn Suchtext vorhanden
        if filter_text:
            filter_lower = filter_text.lower()
            sorted_terms = [t for t in sorted_terms if filter_lower in t.lower()]
        
        for term in sorted_terms:
            self.term_listbox.insert(tk.END, term)
        
        # Update Status
        count = len(sorted_terms)
        total = len(self.glossary_data)
        if filter_text:
            self.status_label.config(text=f"Angezeigt: {count} von {total} Begriffen")
        else:
            self.status_label.config(text=f"Gesamt: {total} Begriffe")
    
    def _on_search(self, *args):
        """Suche in Begriffen"""
        search_text = self.search_var.get()
        self._populate_list(search_text)
    
    def _on_select(self, event):
        """Zeige Definition des ausgewählten Begriffs"""
        selection = self.term_listbox.curselection()
        if selection:
            term = self.term_listbox.get(selection[0])
            definition = self.glossary_data.get(term, '')
            
            self.definition_text.config(state='normal')
            self.definition_text.delete('1.0', tk.END)
            self.definition_text.insert('1.0', f"{term}\n\n{definition}")
            self.definition_text.config(state='disabled')
    
    def _add_term(self):
        """Öffne Dialog zum Hinzufügen eines neuen Begriffs"""
        dialog = AddTermDialog(self, self._on_term_added)
    
    def _on_term_added(self, term, definition):
        """Callback wenn neuer Begriff hinzugefügt wurde"""
        try:
            # Füge zum Dictionary hinzu
            self.glossary_data[term] = definition
            
            # Speichere in Datei
            self._save_glossary()
            
            # Aktualisiere Liste
            self._populate_list()
            
            messagebox.showinfo("Erfolg", f"Begriff '{term}' wurde hinzugefügt!")
        except Exception as e:
            messagebox.showerror("Fehler", f"Begriff konnte nicht gespeichert werden: {e}")
    
    def _save_glossary(self):
        """Speichere Glossar zurück in Markdown-Datei"""
        try:
            # Gruppiere nach Anfangsbuchstabe
            grouped = {}
            for term in sorted(self.glossary_data.keys(), key=str.lower):
                first_letter = term[0].upper() if term else '?'
                if first_letter not in grouped:
                    grouped[first_letter] = []
                grouped[first_letter].append(term)
            
            # Erstelle Markdown-Inhalt
            lines = ["# Glossary\n"]
            
            for letter in sorted(grouped.keys()):
                lines.append(f"\n{letter}\n")
                lines.append("\n|   |   |")
                lines.append("\n|---|---|")
                for term in grouped[letter]:
                    definition = self.glossary_data[term]
                    lines.append(f"\n|{term}|{definition}|")
            
            # Schreibe Datei
            with open(self.glossary_file, 'w', encoding='utf-8') as f:
                f.write(''.join(lines))
        except Exception as e:
            raise Exception(f"Fehler beim Speichern: {e}")
    
    def _select_glossary_file(self):
        """Öffne Dateiauswahl-Dialog für MD-Datei"""
        file_path = filedialog.askopenfilename(
            title="Glossar-Datei auswählen",
            filetypes=[
                ("Markdown-Dateien", "*.md"),
                ("Alle Dateien", "*.*")
            ],
            initialdir=os.path.dirname(self.current_file_path) if self.current_file_path else "data"
        )
        
        if file_path:
            self.current_file_path = file_path
            self.glossary_file = file_path
            self.file_path_label.config(text=file_path)
            self._refresh()
    
    def _refresh(self):
        """Lade Glossar neu"""
        self.glossary_data.clear()
        self._load_glossary()
        self._populate_list()
        self.definition_text.config(state='normal')
        self.definition_text.delete('1.0', tk.END)
        self.definition_text.config(state='disabled')
        messagebox.showinfo("Aktualisiert", f"Glossar wurde neu geladen!\n{len(self.glossary_data)} Begriffe gefunden.")
    
    def _delete_term(self):
        """Lösche den ausgewählten Begriff"""
        selection = self.term_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warnung", "Bitte wählen Sie zuerst einen Begriff aus der Liste aus!")
            return
        
        term = self.term_listbox.get(selection[0])
        
        # Bestätigungsdialog
        confirm = messagebox.askyesno(
            "Begriff löschen",
            f"Möchten Sie den Begriff '{term}' wirklich löschen?\n\nDiese Aktion kann nicht rückgängig gemacht werden."
        )
        
        if confirm:
            try:
                # Entferne aus Dictionary
                del self.glossary_data[term]
                
                # Speichere Glossar
                self._save_glossary()
                
                # Aktualisiere Liste
                self._populate_list()
                
                # Lösche Definition-Anzeige
                self.definition_text.config(state='normal')
                self.definition_text.delete('1.0', tk.END)
                self.definition_text.config(state='disabled')
                
                messagebox.showinfo("Erfolg", f"Begriff '{term}' wurde gelöscht!")
            except Exception as e:
                messagebox.showerror("Fehler", f"Begriff konnte nicht gelöscht werden: {e}")


class AddTermDialog(tk.Toplevel):
    """Dialog zum Hinzufügen eines neuen Begriffs"""
    
    def __init__(self, parent, callback):
        super().__init__(parent)
        
        self.callback = callback
        
        self.title("Neuen Begriff hinzufügen")
        self.geometry("600x400")
        self.configure(bg='#1a1a2e')
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        
        # Zentriere Dialog
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (600 // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (400 // 2)
        self.geometry(f"600x400+{x}+{y}")
    
    def _create_widgets(self):
        """Erstelle Dialog-Komponenten"""
        # Header
        header_label = tk.Label(
            self,
            text="➕ Neuen Begriff hinzufügen",
            font=('Segoe UI', 14, 'bold'),
            bg='#1a1a2e',
            fg='#00d9ff'
        )
        header_label.pack(pady=20)
        
        # Begriff-Eingabe
        term_frame = tk.Frame(self, bg='#1a1a2e')
        term_frame.pack(fill='x', padx=30, pady=10)
        
        term_label = tk.Label(
            term_frame,
            text="Begriff / Akronym:",
            font=('Segoe UI', 11),
            bg='#1a1a2e',
            fg='#ffffff'
        )
        term_label.pack(anchor='w', pady=(0, 5))
        
        self.term_entry = tk.Entry(
            term_frame,
            font=('Segoe UI', 11),
            bg='#16213e',
            fg='#ffffff',
            insertbackground='#00d9ff',
            relief='flat',
            bd=5
        )
        self.term_entry.pack(fill='x')
        self.term_entry.focus()
        
        # Definition-Eingabe
        def_frame = tk.Frame(self, bg='#1a1a2e')
        def_frame.pack(fill='both', expand=True, padx=30, pady=10)
        
        def_label = tk.Label(
            def_frame,
            text="Definition:",
            font=('Segoe UI', 11),
            bg='#1a1a2e',
            fg='#ffffff'
        )
        def_label.pack(anchor='w', pady=(0, 5))
        
        self.definition_text = tk.Text(
            def_frame,
            font=('Segoe UI', 10),
            bg='#16213e',
            fg='#ffffff',
            insertbackground='#00d9ff',
            relief='flat',
            bd=5,
            wrap='word',
            height=8
        )
        self.definition_text.pack(fill='both', expand=True)
        
        # Buttons
        button_frame = tk.Frame(self, bg='#1a1a2e')
        button_frame.pack(fill='x', padx=30, pady=20)
        
        save_button = tk.Button(
            button_frame,
            text="💾 Speichern",
            command=self._save,
            font=('Segoe UI', 11, 'bold'),
            bg='#00d9ff',
            fg='#1a1a2e',
            activebackground='#00b8d4',
            activeforeground='#1a1a2e',
            relief='flat',
            cursor='hand2',
            padx=20,
            pady=10
        )
        save_button.pack(side='left', padx=(0, 10))
        
        cancel_button = tk.Button(
            button_frame,
            text="❌ Abbrechen",
            command=self.destroy,
            font=('Segoe UI', 11),
            bg='#16213e',
            fg='#ffffff',
            activebackground='#0f3460',
            activeforeground='#ffffff',
            relief='flat',
            cursor='hand2',
            padx=20,
            pady=10
        )
        cancel_button.pack(side='left')
    
    def _save(self):
        """Speichere neuen Begriff"""
        term = self.term_entry.get().strip()
        definition = self.definition_text.get('1.0', tk.END).strip()
        
        if not term:
            messagebox.showwarning("Warnung", "Bitte geben Sie einen Begriff ein!")
            return
        
        if not definition:
            messagebox.showwarning("Warnung", "Bitte geben Sie eine Definition ein!")
            return
        
        self.callback(term, definition)
        self.destroy()

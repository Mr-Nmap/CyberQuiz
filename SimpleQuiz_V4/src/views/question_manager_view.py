"""
Question Manager View - Übersicht und Verwaltung aller Fragen
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Optional, Callable
from src.models.question import Question


class QuestionManagerView:
    """View für Fragen-Verwaltung"""
    
    def __init__(self, parent: tk.Widget, theme_mode: str = 'cyber'):
        self.parent = parent
        self.theme_mode = theme_mode
        self.questions: List[Question] = []
        
        # Callbacks
        self.on_edit_question: Optional[Callable] = None
        self.on_delete_question: Optional[Callable] = None
        self.on_delete_all_questions: Optional[Callable] = None
        self.on_create_question: Optional[Callable] = None
        
        # Theme-Farben setzen
        self._set_theme_colors()
        
        self._setup_ui()
    
    def _set_theme_colors(self):
        """Setzt Theme-Farben basierend auf theme_mode"""
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme_mode)
        self.bg_primary = theme.colors['bg_primary']
        self.bg_secondary = theme.colors['bg_secondary']
        self.bg_tertiary = theme.colors['bg_tertiary']
        self.text_primary = theme.colors['text_primary']
        self.accent_primary = theme.colors['accent_primary']
        self.accent_success = theme.colors['accent_success']
        self.accent_error = theme.colors['accent_error']
    
    def _setup_ui(self):
        """Erstellt die UI"""
        self.main_frame = tk.Frame(self.parent, bg=self.bg_primary)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = tk.Frame(self.main_frame, bg=self.bg_primary)
        header_frame.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        title_label = tk.Label(header_frame, text="📋 FRAGEN VERWALTEN",
                              bg=self.bg_primary, fg=self.accent_primary,
                              font=("Consolas", 16, "bold"))
        title_label.pack(side=tk.LEFT)
        
        # Buttons
        button_frame = tk.Frame(header_frame, bg=self.bg_primary)
        button_frame.pack(side=tk.RIGHT)
        
        self.create_btn = tk.Button(button_frame, text="➕ Neue Frage",
                              command=self._on_create_clicked,
                              bg=self.accent_success, fg='#000000',
                              activebackground=self.accent_success, activeforeground='#000000',
                              relief=tk.FLAT, borderwidth=0,
                              padx=15, pady=8, font=("Consolas", 10, "bold"))
        self.create_btn.pack(side=tk.LEFT, padx=5)
        
        # Filter-Tabs
        filter_frame = tk.Frame(self.main_frame, bg=self.bg_primary)
        filter_frame.pack(fill=tk.X, padx=20, pady=(0, 5))
        
        self.current_filter = 'all'  # 'all', 'corrected', 'uncorrected'
        self.filter_buttons = {}
        
        filters = [
            ('all', '📋 Alle'),
            ('corrected', '✅ Korrigiert'),
            ('uncorrected', '❌ Unkorrigiert')
        ]
        
        for filter_key, filter_label in filters:
            btn = tk.Button(filter_frame, text=filter_label,
                          command=lambda k=filter_key: self._set_filter(k),
                          bg=self.bg_secondary, fg=self.text_primary,
                          activebackground=self.bg_tertiary, activeforeground=self.accent_primary,
                          relief=tk.FLAT, borderwidth=1,
                          padx=12, pady=6, font=("Consolas", 10))
            btn.pack(side=tk.LEFT, padx=(0, 5))
            self.filter_buttons[filter_key] = btn
        
        self._update_filter_buttons()
        
        # Suchleiste
        search_frame = tk.Frame(self.main_frame, bg=self.bg_secondary)
        search_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        tk.Label(search_frame, text="🔍 Suche:", bg=self.bg_secondary, fg=self.accent_primary,
                font=("Consolas", 10)).pack(side=tk.LEFT, padx=(10, 5), pady=10)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self._filter_questions())
        
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                               bg=self.bg_tertiary, fg=self.text_primary,
                               insertbackground=self.text_primary,
                               relief=tk.FLAT, borderwidth=1,
                               font=("Consolas", 10))
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), pady=10)
        
        # Fragen-Liste mit Treeview
        list_frame = tk.Frame(self.main_frame, bg=self.bg_primary)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview - Feste Spaltenreihenfolge: ID, Fragenummer, Frage, Richtige Antwort, Screenshot, Korrigiert
        columns = ("id", "question_number", "question", "answers", "screenshot", "corrected")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings",
                                yscrollcommand=scrollbar.set, height=15)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree.yview)
        
        # Feste Spaltenreihenfolge (nicht änderbar)
        self.column_order = ["id", "question_number", "question", "answers", "screenshot", "corrected"]
        
        # Spalten-Header setzen
        self.tree.heading("id", text="ID", command=lambda: self._sort_by_column("id"))
        self.tree.heading("question_number", text="Fragenummer", command=lambda: self._sort_by_column("question_number"))
        self.tree.heading("question", text="Frage")
        self.tree.heading("answers", text="Richtige Antworten")
        self.tree.heading("screenshot", text="Screenshot", command=lambda: self._sort_by_column("screenshot"))
        self.tree.heading("corrected", text="Korrigiert", command=lambda: self._sort_by_column("corrected"))
        
        # Spaltenbreiten konfigurieren
        self.tree.column("id", width=50, anchor=tk.CENTER, stretch=False)
        self.tree.column("question_number", width=100, anchor=tk.CENTER, stretch=False)
        self.tree.column("question", width=400, stretch=True)
        self.tree.column("answers", width=150, anchor=tk.CENTER, stretch=True)
        self.tree.column("screenshot", width=90, anchor=tk.CENTER, stretch=False)
        self.tree.column("corrected", width=90, anchor=tk.CENTER, stretch=False)
        
        # Doppelklick zum Bearbeiten
        self.tree.bind("<Double-1>", lambda e: self._on_edit_clicked())
        
        # Aktions-Buttons
        action_frame = tk.Frame(self.main_frame, bg=self.bg_primary)
        action_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        self.edit_btn = tk.Button(action_frame, text="✏️ Bearbeiten",
                            command=self._on_edit_clicked,
                            bg=self.bg_secondary, fg=self.accent_primary,
                            activebackground=self.bg_tertiary, activeforeground=self.accent_primary,
                            relief=tk.FLAT, borderwidth=1,
                            padx=15, pady=8, font=("Consolas", 10))
        self.edit_btn.pack(side=tk.LEFT, padx=5)
        
        self.delete_btn = tk.Button(action_frame, text="🗑️ Löschen",
                              command=self._on_delete_clicked,
                              bg=self.bg_secondary, fg=self.accent_error,
                              activebackground=self.bg_tertiary, activeforeground=self.accent_error,
                              relief=tk.FLAT, borderwidth=1,
                              padx=15, pady=8, font=("Consolas", 10))
        self.delete_btn.pack(side=tk.LEFT, padx=5)
        
        self.delete_all_btn = tk.Button(action_frame, text="🗑️ Alle Fragen löschen",
                              command=self._on_delete_all_clicked,
                              bg=self.bg_secondary, fg=self.accent_error,
                              activebackground=self.bg_tertiary, activeforeground=self.accent_error,
                              relief=tk.FLAT, borderwidth=1,
                              padx=15, pady=8, font=("Consolas", 10))
        self.delete_all_btn.pack(side=tk.LEFT, padx=5)
        
        # Info-Label
        self.info_label = tk.Label(action_frame, text="",
                                   bg=self.bg_primary, fg=self.text_primary,
                                   font=("Consolas", 9))
        self.info_label.pack(side=tk.RIGHT, padx=10)
    
    
    def _sort_by_column(self, col):
        """Sortiert die Tabelle nach der angegebenen Spalte"""
        # Toggle Sortierrichtung
        if not hasattr(self, '_sort_reverse'):
            self._sort_reverse = {}
        
        self._sort_reverse[col] = not self._sort_reverse.get(col, False)
        reverse = self._sort_reverse[col]
        
        # Sortiere Fragen
        if col == "id":
            self.questions.sort(key=lambda q: int(q.id) if isinstance(q.id, str) else q.id, reverse=reverse)
        elif col == "question_number":
            # Konvertiere zu int für Sortierung (kann str oder int sein)
            self.questions.sort(key=lambda q: int(q.question_number) if isinstance(q.question_number, str) else q.question_number, reverse=reverse)
        elif col == "screenshot":
            self.questions.sort(key=lambda q: (q.has_screenshot, getattr(q, 'screenshot_count', 0)), reverse=reverse)
        elif col == "corrected":
            self.questions.sort(key=lambda q: getattr(q, 'manually_corrected', False), reverse=reverse)
        
        # Aktualisiere Anzeige
        self._update_tree()
        
        # Zeige Sortier-Indikator im Header
        arrow = " ▼" if reverse else " ▲"
        column_names = {
            "id": "ID",
            "question_number": "Fragenummer",
            "screenshot": "Screenshot",
            "corrected": "Korrigiert"
        }
        
        # Aktualisiere alle Header
        for c in ["id", "question_number", "screenshot", "corrected"]:
            text = column_names[c]
            if c == col:
                text += arrow
            self.tree.heading(c, text=text, command=lambda c=c: self._sort_by_column(c))
    
    def load_questions(self, questions: List[Question]):
        """Lädt Fragen in die Liste"""
        self.questions = questions
        self._update_tree()
    
    def _update_tree(self):
        """Aktualisiert die Treeview"""
        # Lösche alte Einträge
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Filter anwenden
        search_text = self.search_var.get().lower()
        filtered_questions = [q for q in self.questions 
                             if search_text in q.question_text.lower() or
                                search_text in str(q.question_number)]
        
        # Korrigiert-Filter anwenden
        if self.current_filter == 'corrected':
            filtered_questions = [q for q in filtered_questions if getattr(q, 'manually_corrected', False)]
        elif self.current_filter == 'uncorrected':
            filtered_questions = [q for q in filtered_questions if not getattr(q, 'manually_corrected', False)]
        
        # Füge Fragen hinzu
        for question in filtered_questions:
            # Frage-Text (vollständig, ohne Kürzung)
            text = question.question_text
            
            # Screenshot-Anzeige
            screenshot_count = getattr(question, 'screenshot_count', 0)
            if question.has_screenshot and screenshot_count > 0:
                screenshot_text = f"📷 {screenshot_count}"
            elif question.has_screenshot:
                screenshot_text = "📷 1"
            else:
                screenshot_text = "-"
            
            # Korrigiert-Status
            corrected_text = "✅" if getattr(question, 'manually_corrected', False) else "—"
            
            # Erstelle values basierend auf column_order (inkl. question)
            values_dict = {
                "question": text,
                "id": question.id,
                "question_number": question.question_number,
                "screenshot": screenshot_text,
                "answers": ", ".join(question.correct_answers),
                "corrected": corrected_text
            }
            
            values = tuple(values_dict[col] for col in self.column_order)
            
            self.tree.insert("", tk.END, values=values, tags=(str(question.id),))
        
        # Update Info
        corrected_count = sum(1 for q in self.questions if getattr(q, 'manually_corrected', False))
        self.info_label.config(text=f"{len(filtered_questions)} von {len(self.questions)} Fragen | ✅ {corrected_count} korrigiert")
    
    def _set_filter(self, filter_key):
        """Setzt den aktiven Filter"""
        self.current_filter = filter_key
        self._update_filter_buttons()
        self._update_tree()
    
    def _update_filter_buttons(self):
        """Aktualisiert die Filter-Button-Darstellung"""
        for key, btn in self.filter_buttons.items():
            if key == self.current_filter:
                btn.config(bg=self.accent_primary, fg='#000000',
                          font=("Consolas", 10, "bold"))
            else:
                btn.config(bg=self.bg_secondary, fg=self.text_primary,
                          font=("Consolas", 10))
    
    def _filter_questions(self):
        """Filtert Fragen basierend auf Suchtext"""
        self._update_tree()
    
    def _on_edit_clicked(self):
        """Callback für Bearbeiten Button"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Keine Auswahl", "Bitte wählen Sie eine Frage aus.")
            return
        
        # Hole Frage-ID aus Tags
        item = selection[0]
        tags = self.tree.item(item, "tags")
        if tags:
            question_id = int(tags[0])
            question = next((q for q in self.questions if q.id == question_id), None)
            if question and self.on_edit_question:
                self.on_edit_question(question)
    
    def _on_delete_clicked(self):
        """Callback für Löschen Button - unterstützt mehrere Fragen"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Keine Auswahl", "Bitte wählen Sie mindestens eine Frage aus.")
            return
        
        # Sammle alle ausgewählten Fragen
        questions_to_delete = []
        for item in selection:
            tags = self.tree.item(item, "tags")
            if tags:
                question_id = int(tags[0])
                question = next((q for q in self.questions if q.id == question_id), None)
                if question:
                    questions_to_delete.append(question)
        
        if not questions_to_delete:
            return
        
        # Direkt löschen ohne Bestätigung
        for question in questions_to_delete:
            if self.on_delete_question:
                self.on_delete_question(question)
    
    def _on_delete_all_clicked(self):
        """Callback für Alle Fragen löschen Button"""
        if self.on_delete_all_questions:
            self.on_delete_all_questions()
    
    def _on_create_clicked(self):
        """Callback für Neue Frage Button"""
        if self.on_create_question:
            self.on_create_question()
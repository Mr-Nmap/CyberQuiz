"""
Question Edit Dialog - Dialog zum Bearbeiten von Fragen
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable
from src.models.question import Question


class QuestionEditDialog(tk.Toplevel):
    """Dialog zum Bearbeiten einer Frage"""
    
    def __init__(self, parent, question: Question, on_save_callback: Optional[Callable] = None, theme_mode: str = 'purple', font_size: int = 10):
        super().__init__(parent)
        
        self.question = question
        self.on_save_callback = on_save_callback
        self.result = None  # 'save' oder 'discard'
        self.theme_mode = theme_mode
        self.font_size = font_size
        
        # Lade Theme-Farben
        from src.ui.modern_theme import ModernTheme
        self.theme = ModernTheme(theme_mode)
        
        self.title("✏️ Frage bearbeiten")
        self.geometry("800x650")
        self.minsize(600, 450)
        self.resizable(True, True)
        self.transient(parent)
        self.grab_set()
        
        # Setze Dialog-Hintergrundfarbe
        self.configure(bg=self.theme.colors['bg_primary'])
        
        self._setup_ui()
        self._load_question_data()
        
        # Zentriere Dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def _setup_ui(self):
        """Erstellt die UI"""
        main_frame = tk.Frame(self, bg=self.theme.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Fragetext
        tk.Label(
            main_frame,
            text="Fragetext:",
            font=("Arial", self.font_size, "bold"),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['accent_primary']
        ).pack(anchor=tk.W, pady=(0, 5))
        
        self.question_text = tk.Text(
            main_frame,
            wrap=tk.WORD,
            height=6,
            font=('Consolas', self.font_size),
            bg=self.theme.colors['bg_secondary'],
            fg=self.theme.colors['text_primary'],
            insertbackground=self.theme.colors['text_primary']
        )
        self.question_text.pack(fill=tk.X, pady=(0, 10))
        
        # Antwortoptionen
        options_header = tk.Frame(main_frame, bg=self.theme.colors['bg_primary'])
        options_header.pack(fill=tk.X, pady=(10, 5))
        
        tk.Label(
            options_header,
            text="Antwortoptionen:",
            font=("Arial", self.font_size, "bold"),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['accent_primary']
        ).pack(side=tk.LEFT)
        
        # Buttons zum Hinzufügen/Löschen
        ttk.Button(
            options_header,
            text="➕ Option hinzufügen",
            command=self._add_new_option
        ).pack(side=tk.RIGHT, padx=5)
        
        # Scrollbarer Frame für Optionen
        options_container = tk.Frame(main_frame, bg=self.theme.colors['bg_primary'])
        options_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        canvas = tk.Canvas(
            options_container,
            height=200,
            bg=self.theme.colors['bg_primary'],
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(options_container, orient="vertical", command=canvas.yview)
        self.options_frame = tk.Frame(canvas, bg=self.theme.colors['bg_primary'])
        
        self.options_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.options_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.option_entries = []
        self.option_correct_vars = []
        self.option_row_frames = []
        
        # Explanation
        tk.Label(
            main_frame,
            text="Erklärung (Explanation):",
            font=("Arial", self.font_size, "bold"),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['accent_primary']
        ).pack(anchor=tk.W, pady=(10, 5))
        
        self.explanation_text = tk.Text(
            main_frame,
            wrap=tk.WORD,
            height=6,
            font=('Consolas', self.font_size),
            bg=self.theme.colors['bg_secondary'],
            fg=self.theme.colors['text_primary'],
            insertbackground=self.theme.colors['text_primary']
        )
        self.explanation_text.pack(fill=tk.X, pady=(0, 10))
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg=self.theme.colors['bg_primary'])
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(
            button_frame,
            text="✅ Änderung übernehmen",
            command=self._on_save,
            style="Accent.TButton"
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="❌ Verwerfen",
            command=self._on_discard
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Label(
            button_frame,
            text="💡 Tipp: Markiere die richtigen Antworten mit dem Häkchen",
            font=("Arial", self.font_size - 1),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_secondary']
        ).pack(side=tk.RIGHT, padx=5)
    
    def _load_question_data(self):
        """Lädt die Fragendaten in die UI"""
        # Fragetext
        self.question_text.insert("1.0", self.question.question_text)
        
        # Antwortoptionen
        for i, option in enumerate(self.question.options):
            is_correct = option.id in self.question.correct_answers
            self._add_option_row(i, option, is_correct)
        
        # Explanation
        if hasattr(self.question, 'explanation') and self.question.explanation:
            self.explanation_text.insert("1.0", self.question.explanation)
        
        # Force UI update
        self.options_frame.update_idletasks()
    
    def _add_option_row(self, index: int, option, is_correct: bool):
        """Fügt eine Antwortoption-Zeile hinzu"""
        row_frame = tk.Frame(self.options_frame, bg=self.theme.colors['bg_primary'])
        row_frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Checkbox für "richtig"
        correct_var = tk.BooleanVar(value=is_correct)
        checkbox = ttk.Checkbutton(row_frame, variable=correct_var, text="✓")
        checkbox.pack(side=tk.LEFT, padx=(0, 5))
        
        # Label
        label = tk.Label(
            row_frame,
            text=f"Option {index + 1}:",
            width=10,
            font=("Arial", self.font_size),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_primary']
        )
        label.pack(side=tk.LEFT)
        
        # Entry für Text
        entry = tk.Entry(
            row_frame,
            font=('Consolas', self.font_size),
            width=50,
            bg=self.theme.colors['bg_secondary'],
            fg=self.theme.colors['text_primary'],
            insertbackground=self.theme.colors['text_primary']
        )
        entry.insert(0, option.text)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # Löschen-Button
        delete_btn = ttk.Button(
            row_frame,
            text="🗑️",
            width=3,
            command=lambda: self._delete_option(row_frame)
        )
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Speichere Option-Objekt und Variablen
        self.option_entries.append((option, entry))
        self.option_correct_vars.append(correct_var)
        self.option_row_frames.append(row_frame)
    
    def _on_save(self):
        """Speichert die Änderungen"""
        # Validierung
        new_question_text = self.question_text.get("1.0", tk.END).strip()
        if not new_question_text:
            messagebox.showerror("Fehler", "Fragetext darf nicht leer sein!")
            return
        
        # Sammle Optionen und richtige Antworten
        from src.models.question import Option
        new_options = []
        new_correct_answers = []
        
        for i, ((option, entry), correct_var) in enumerate(zip(self.option_entries, self.option_correct_vars)):
            option_text = entry.get().strip()
            if not option_text:
                messagebox.showerror("Fehler", f"Option {i + 1} darf nicht leer sein!")
                return
            
            # Erstelle neue Option mit aktualisierter ID (A, B, C, D...)
            new_id = chr(65 + i)  # 65 = 'A'
            new_option = Option(id=new_id, text=option_text)
            new_options.append(new_option)
            
            # Prüfe ob als richtig markiert
            if correct_var.get():
                new_correct_answers.append(new_id)
        
        if not new_correct_answers:
            messagebox.showerror("Fehler", "Mindestens eine Antwort muss als richtig markiert sein!")
            return
        
        # Hole Explanation
        new_explanation = self.explanation_text.get("1.0", tk.END).strip()
        
        # Aktualisiere Question-Objekt
        self.question.question_text = new_question_text
        self.question.options = new_options
        self.question.correct_answers = new_correct_answers
        self.question.explanation = new_explanation
        
        self.result = 'save'
        
        # Callback aufrufen
        if self.on_save_callback:
            self.on_save_callback(self.question)
        
        self.destroy()
    
    def _add_new_option(self):
        """Fügt eine neue Antwortoption hinzu"""
        from src.models.question import Option
        
        # Berechne nächste Option-ID (A, B, C, D, E, F...)
        next_index = len(self.option_entries)
        next_id = chr(65 + next_index)  # 65 = 'A'
        
        if next_index >= 26:
            messagebox.showwarning("Limit erreicht", "Maximal 26 Optionen (A-Z) möglich!")
            return
        
        # Erstelle neue Option
        new_option = Option(id=next_id, text="")
        
        # Füge Option-Zeile hinzu
        self._add_option_row(next_index, new_option, False)
        
        # Update UI
        self.options_frame.update_idletasks()
    
    def _delete_option(self, row_frame):
        """Löscht eine Antwortoption"""
        # Mindestens 2 Optionen müssen bleiben
        if len(self.option_entries) <= 2:
            messagebox.showwarning("Warnung", "Mindestens 2 Antwortoptionen müssen vorhanden sein!")
            return
        
        # Finde Index der zu löschenden Option
        try:
            index = self.option_row_frames.index(row_frame)
        except ValueError:
            return
        
        # Entferne aus Listen
        self.option_entries.pop(index)
        self.option_correct_vars.pop(index)
        self.option_row_frames.pop(index)
        
        # Entferne UI-Element
        row_frame.destroy()
        
        # Aktualisiere Labels und IDs
        self._update_option_labels()
    
    def _update_option_labels(self):
        """Aktualisiert die Option-Labels nach dem Löschen"""
        for i, row_frame in enumerate(self.option_row_frames):
            # Finde Label-Widget in row_frame
            for widget in row_frame.winfo_children():
                if isinstance(widget, tk.Label) and widget.cget("text").startswith("Option"):
                    widget.config(text=f"Option {i + 1}:")
                    break
    
    def _on_discard(self):
        """Verwirft die Änderungen"""
        if messagebox.askyesno("Änderungen verwerfen?", "Möchten Sie die Änderungen wirklich verwerfen?"):
            self.result = 'discard'
            self.destroy()

"""
Quiz Tab UI Component
Handles the quiz interface with questions, answers, and navigation
"""

import tkinter as tk
from tkinter import ttk


class QuizTab:
    """Quiz Tab UI Component"""
    
    def __init__(self, parent, app):
        """
        Initialize Quiz Tab
        
        Args:
            parent: Parent notebook widget
            app: Main application instance
        """
        self.app = app
        self.tab = ttk.Frame(parent)
        parent.add(self.tab, text="Quiz")
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the Quiz Tab UI"""
        # Frage-Frame
        question_frame = ttk.LabelFrame(self.tab, text="Frage")
        question_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Frage-Text
        self.app.question_text = tk.Text(
            question_frame, 
            wrap=tk.WORD, 
            height=5, 
            font=(self.app.font_family, self.app.font_size.get())
        )
        self.app.question_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.app.question_text.config(state=tk.DISABLED)
        
        # Toolbar für Markierfunktion
        self._setup_highlight_toolbar(question_frame)
        
        # Antworten-Frame
        answers_frame = ttk.LabelFrame(self.tab, text="Antworten")
        answers_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Antworten-Container
        self.app.answers_container = ttk.Frame(answers_frame)
        self.app.answers_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Erklärung-Frame
        self._setup_explanation_frame()
        
        # Merksatz-Frame
        self._setup_merksatz_frame()
        
        # Persönliche Notizen-Frame
        self._setup_notes_frame()
        
        # Statistik und Filter-Frame
        self._setup_stats_filter_frame()
        
        # Navigations-Frame (fest am unteren Rand)
        self._setup_navigation_frame()
    
    def _setup_highlight_toolbar(self, parent):
        """Setup highlighting toolbar"""
        highlight_toolbar = ttk.Frame(parent)
        highlight_toolbar.pack(fill=tk.X, padx=5, pady=(0, 5))
        
        ttk.Label(highlight_toolbar, text="✨ Signalwörter markieren:").pack(side=tk.LEFT, padx=5)
        ttk.Button(
            highlight_toolbar, 
            text="🟡 Gelb", 
            command=lambda: self.app._highlight_selection('yellow')
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            highlight_toolbar, 
            text="🟢 Grün", 
            command=lambda: self.app._highlight_selection('green')
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            highlight_toolbar, 
            text="🔵 Blau", 
            command=lambda: self.app._highlight_selection('blue')
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            highlight_toolbar, 
            text="🟠 Orange", 
            command=lambda: self.app._highlight_selection('orange')
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            highlight_toolbar, 
            text="❌ Entfernen", 
            command=self.app._remove_highlight
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            highlight_toolbar, 
            text="🗑️ Alle löschen", 
            command=self.app._clear_all_highlights
        ).pack(side=tk.LEFT, padx=2)
        
        # Text-Highlighter initialisieren (nach UI-Setup)
        self.app.after(100, self.app.feature_integration.init_text_highlighter)
    
    def _setup_explanation_frame(self):
        """Setup explanation frame"""
        explanation_header_frame = ttk.Frame(self.tab)
        explanation_header_frame.pack(fill=tk.X, padx=10, pady=(5, 0))
        
        explanation_title = ttk.Label(explanation_header_frame, text="Erklärung")
        explanation_title.pack(side=tk.LEFT)
        
        # Checkbox zum Ein-/Ausblenden der Erklärung
        self.app.show_explanation_var = tk.BooleanVar(value=True)
        self.app.show_explanation_chk = ttk.Checkbutton(
            explanation_header_frame, 
            text="Anzeigen",
            variable=self.app.show_explanation_var,
            command=self.app._toggle_explanation_visibility
        )
        self.app.show_explanation_chk.pack(side=tk.RIGHT)
        
        self.app.explanation_frame = ttk.Frame(self.tab)
        self.app.explanation_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Erklärungstext
        self.app.explanation_text = tk.Text(
            self.app.explanation_frame, 
            wrap=tk.WORD, 
            height=4, 
            font=(self.app.font_family, self.app.font_size.get())
        )
        self.app.explanation_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=(5, 2))
        self.app.explanation_text.config(state=tk.DISABLED)
    
    def _setup_merksatz_frame(self):
        """Setup Merksatz frame"""
        merksatz_header_frame = ttk.Frame(self.tab)
        merksatz_header_frame.pack(fill=tk.X, padx=10, pady=(5, 0))
        
        merksatz_title = ttk.Label(merksatz_header_frame, text="💡 Merksatz")
        merksatz_title.pack(side=tk.LEFT)
        
        # Checkbox zum Ein-/Ausblenden des Merksatzes
        self.app.show_merksatz_var = tk.BooleanVar(value=True)
        self.app.show_merksatz_chk = ttk.Checkbutton(
            merksatz_header_frame, 
            text="Anzeigen",
            variable=self.app.show_merksatz_var,
            command=self.app._toggle_merksatz_visibility
        )
        self.app.show_merksatz_chk.pack(side=tk.RIGHT)
        
        self.app.merksatz_frame = ttk.Frame(self.tab)
        self.app.merksatz_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Merksatz-Text
        self.app.merksatz_text = tk.Text(
            self.app.merksatz_frame, 
            wrap=tk.WORD, 
            height=3, 
            font=(self.app.font_family, self.app.font_size.get())
        )
        self.app.merksatz_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.app.merksatz_text.config(state=tk.DISABLED, bg="#f0f8ff")
    
    def _setup_notes_frame(self):
        """Setup personal notes frame"""
        self.app.notes_frame = ttk.LabelFrame(self.tab, text="📝 Persönliche Notizen")
        self.app.notes_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Notizen-Text
        self.app.notes_text = tk.Text(
            self.app.notes_frame, 
            wrap=tk.WORD, 
            height=3, 
            font=(self.app.font_family, self.app.font_size.get())
        )
        self.app.notes_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.app.notes_text.config(bg="#fff9e6")
        
        # Notizen speichern bei Änderung
        self.app.notes_text.bind('<KeyRelease>', self.app._on_notes_changed)
        self.app.notes_text.bind('<FocusOut>', self.app._on_notes_changed)
    
    def _setup_stats_filter_frame(self):
        """Setup statistics and filter frame"""
        stats_frame = ttk.LabelFrame(self.tab, text="Statistik & Filter")
        stats_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Links: Statistik
        stats_inner_frame = ttk.Frame(stats_frame)
        stats_inner_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=5)
        
        # Statistik-Anzeige
        self.app.stats_label = ttk.Label(
            stats_inner_frame, 
            text="Richtig: 0 | Falsch: 0 | Unbeantwortet: 0"
        )
        self.app.stats_label.pack(side=tk.LEFT, padx=5)
        
        # Rechts: Filter-Optionen
        filter_frame = ttk.Frame(stats_frame)
        filter_frame.pack(side=tk.RIGHT, fill=tk.X, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="Anzeigen:").pack(side=tk.LEFT, padx=(0, 5))
        
        # Filter-Optionen für Quiz-Tab
        self.app.quiz_filter_var = tk.StringVar(value="all")
        
        ttk.Radiobutton(
            filter_frame, 
            text="Alle", 
            variable=self.app.quiz_filter_var, 
            value="all",
            command=self.app._apply_quiz_filter
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            filter_frame, 
            text="Favoriten", 
            variable=self.app.quiz_filter_var, 
            value="favorites",
            command=self.app._apply_quiz_filter
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            filter_frame, 
            text="Falsch beantwortet", 
            variable=self.app.quiz_filter_var, 
            value="wrong",
            command=self.app._apply_quiz_filter
        ).pack(side=tk.LEFT, padx=5)
    
    def _setup_navigation_frame(self):
        """Setup navigation frame (fixed at bottom)"""
        nav_frame = ttk.Frame(self.tab)
        nav_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        
        # Zurück-Button
        self.app.prev_btn = ttk.Button(nav_frame, text="Zurück", command=self.app._prev_question)
        self.app.prev_btn.pack(side=tk.LEFT, padx=5)
        
        # Antwort prüfen-Button
        self.app.check_btn = ttk.Button(nav_frame, text="Antwort prüfen", command=self.app._check_answer)
        self.app.check_btn.pack(side=tk.LEFT, padx=5)
        
        # Weiter-Button
        self.app.next_btn = ttk.Button(nav_frame, text="Weiter", command=self.app._next_question)
        self.app.next_btn.pack(side=tk.LEFT, padx=5)
        
        # Zu Frage springen-Button
        self.app.goto_btn = ttk.Button(nav_frame, text="Zu Frage springen", command=self.app._goto_question_dialog)
        self.app.goto_btn.pack(side=tk.LEFT, padx=5)
        
        # Favorit-Button
        self.app.favorite_btn = ttk.Button(nav_frame, text="♡ Favorit", command=self.app._toggle_favorite)
        self.app.favorite_btn.pack(side=tk.LEFT, padx=5)
        
        # Random-Modus Checkbox
        random_checkbox = ttk.Checkbutton(
            nav_frame, 
            text="Zufällige Fragenreihenfolge", 
            variable=self.app.random_mode,
            command=self.app._toggle_random_mode
        )
        random_checkbox.pack(side=tk.LEFT, padx=10)
        
        # Gemischte Antworten Checkbox
        shuffle_checkbox = ttk.Checkbutton(
            nav_frame, 
            text="Gemischte Antwortoptionen", 
            variable=self.app.shuffle_answers
        )
        shuffle_checkbox.pack(side=tk.LEFT, padx=10)

        # Fragenzähler
        self.app.counter_label = ttk.Label(nav_frame, text="Frage 0/0")
        self.app.counter_label.pack(side=tk.RIGHT, padx=10)

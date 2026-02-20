"""
Flashcard View - UI für Lernkarten-Modus
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable
from src.models.question import Question
from src.events.event_bus import EventBus


class FlashcardView:
    """
    View für Lernkarten-Modus
    Zeigt Fragen als Lernkarten an
    """
    
    def __init__(self, parent: tk.Widget, event_bus: Optional[EventBus] = None, theme_mode: str = 'cyber'):
        self.parent = parent
        self.event_bus = event_bus
        self.theme_mode = theme_mode
        
        self.current_question: Optional[Question] = None
        self.show_answer: bool = False
        
        self.on_reveal_answer: Optional[Callable] = None
        self.on_mark_known: Optional[Callable] = None
        self.on_mark_unknown: Optional[Callable] = None
        self.on_next_card: Optional[Callable] = None
        self.on_previous_card: Optional[Callable] = None
        
        # Theme-Farben basierend auf Modus
        self._set_theme_colors()
        
        self.setup_ui()
    
    def _set_theme_colors(self):
        """Setzt Theme-Farben basierend auf theme_mode"""
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme_mode)
        self.bg_color = theme.colors['bg_secondary']
        self.fg_color = theme.colors['text_primary']
    
    def setup_ui(self):
        """Erstellt die UI-Komponenten"""
        self.main_frame = ttk.Frame(self.parent)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self._create_progress_section()
        self._create_card_section()
        self._create_action_section()
        self._create_navigation_section()
    
    def _create_progress_section(self):
        """Erstellt den Fortschritts-Bereich"""
        progress_frame = ttk.LabelFrame(self.main_frame, text="Fortschritt", padding=10)
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.progress_label = ttk.Label(progress_frame, text="Karte 0/0")
        self.progress_label.pack(side=tk.LEFT)
        
        self.stats_label = ttk.Label(progress_frame, text="Bekannt: 0 | Unbekannt: 0")
        self.stats_label.pack(side=tk.RIGHT)
    
    def _create_card_section(self):
        """Erstellt den Karten-Bereich"""
        card_frame = ttk.LabelFrame(self.main_frame, text="Lernkarte", padding=20)
        card_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Frage
        self.question_label = ttk.Label(card_frame, text="Frage:", font=("Arial", 10, "bold"))
        self.question_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.question_text = tk.Text(
            card_frame,
            wrap=tk.WORD,
            height=6,
            font=("Consolas", 11),
            state=tk.DISABLED,
            bg=self.bg_color,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.SUNKEN,
            borderwidth=1
        )
        self.question_text.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Antwort (versteckt bis reveal)
        self.answer_label = ttk.Label(card_frame, text="Antwort:", font=("Arial", 10, "bold"))
        
        self.answer_text = tk.Text(
            card_frame,
            wrap=tk.WORD,
            height=4,
            font=("Consolas", 11),
            state=tk.DISABLED,
            bg=self.bg_color,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.SUNKEN,
            borderwidth=1
        )
    
    def _create_action_section(self):
        """Erstellt den Aktions-Bereich"""
        action_frame = ttk.Frame(self.main_frame)
        action_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.reveal_button = ttk.Button(
            action_frame,
            text="🔍 Antwort anzeigen",
            command=self._on_reveal_clicked,
            style="Accent.TButton"
        )
        self.reveal_button.pack(side=tk.LEFT, padx=5)
        
        self.known_button = ttk.Button(
            action_frame,
            text="✓ Gewusst",
            command=self._on_known_clicked,
            state=tk.DISABLED
        )
        self.known_button.pack(side=tk.LEFT, padx=5)
        
        self.unknown_button = ttk.Button(
            action_frame,
            text="✗ Nicht gewusst",
            command=self._on_unknown_clicked,
            state=tk.DISABLED
        )
        self.unknown_button.pack(side=tk.LEFT, padx=5)
    
    def _create_navigation_section(self):
        """Erstellt die Navigation"""
        nav_frame = ttk.Frame(self.main_frame)
        nav_frame.pack(fill=tk.X)
        
        self.prev_button = ttk.Button(
            nav_frame,
            text="◀ Zurück",
            command=self._on_previous_clicked
        )
        self.prev_button.pack(side=tk.LEFT, padx=5)
        
        self.next_button = ttk.Button(
            nav_frame,
            text="Weiter ▶",
            command=self._on_next_clicked
        )
        self.next_button.pack(side=tk.LEFT, padx=5)
    
    def display_card(self, question: Question):
        """
        Zeigt eine Lernkarte an
        
        Args:
            question: Die anzuzeigende Frage
        """
        self.current_question = question
        self.show_answer = False
        
        # Frage anzeigen
        self.question_text.config(state=tk.NORMAL)
        self.question_text.delete(1.0, tk.END)
        self.question_text.insert(1.0, question.question_text)
        self.question_text.config(state=tk.DISABLED)
        
        # Antwort verstecken
        self.answer_label.pack_forget()
        self.answer_text.pack_forget()
        
        # Buttons zurücksetzen
        self.reveal_button.config(state=tk.NORMAL)
        self.known_button.config(state=tk.DISABLED)
        self.unknown_button.config(state=tk.DISABLED)
    
    def reveal_answer(self):
        """Zeigt die Antwort an"""
        if not self.current_question:
            return
        
        self.show_answer = True
        
        # Antwort-Text erstellen
        correct_texts = self.current_question.get_correct_option_texts()
        answer_display = "\n".join(f"• {text}" for text in correct_texts)
        
        # Antwort anzeigen
        self.answer_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.answer_text.config(state=tk.NORMAL)
        self.answer_text.delete(1.0, tk.END)
        self.answer_text.insert(1.0, answer_display)
        self.answer_text.config(state=tk.DISABLED)
        self.answer_text.pack(fill=tk.BOTH, expand=True)
        
        # Buttons aktivieren
        self.reveal_button.config(state=tk.DISABLED)
        self.known_button.config(state=tk.NORMAL)
        self.unknown_button.config(state=tk.NORMAL)
    
    def update_progress(self, current: int, total: int):
        """
        Aktualisiert die Fortschritts-Anzeige
        
        Args:
            current: Aktuelle Karte (1-basiert)
            total: Gesamt-Anzahl Karten
        """
        self.progress_label.config(text=f"Karte {current}/{total}")
    
    def update_stats(self, known: int, unknown: int):
        """
        Aktualisiert die Statistik-Anzeige
        
        Args:
            known: Anzahl bekannter Karten
            unknown: Anzahl unbekannter Karten
        """
        self.stats_label.config(text=f"Bekannt: {known} | Unbekannt: {unknown}")
    
    def enable_navigation(self, prev: bool = True, next: bool = True):
        """
        Aktiviert/Deaktiviert Navigation-Buttons
        
        Args:
            prev: Ob "Zurück" aktiviert sein soll
            next: Ob "Weiter" aktiviert sein soll
        """
        self.prev_button.config(state=tk.NORMAL if prev else tk.DISABLED)
        self.next_button.config(state=tk.NORMAL if next else tk.DISABLED)
    
    def _on_reveal_clicked(self):
        """Callback für Reveal-Button"""
        self.reveal_answer()
        if self.on_reveal_answer:
            self.on_reveal_answer()
    
    def _on_known_clicked(self):
        """Callback für Known-Button"""
        if self.on_mark_known:
            self.on_mark_known()
    
    def _on_unknown_clicked(self):
        """Callback für Unknown-Button"""
        if self.on_mark_unknown:
            self.on_mark_unknown()
    
    def _on_next_clicked(self):
        """Callback für Next-Button"""
        if self.on_next_card:
            self.on_next_card()
    
    def _on_previous_clicked(self):
        """Callback für Previous-Button"""
        if self.on_previous_card:
            self.on_previous_card()
    
    def cleanup(self):
        """Räumt Ressourcen auf"""
        self.current_question = None
        self.show_answer = False

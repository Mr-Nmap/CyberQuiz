"""
Quiz View - UI für Quiz-Modus
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable
from src.models.question import Question
from src.events.event_bus import EventBus
from .base_view import BaseView


class QuizView(BaseView):
    """
    View für Quiz-Modus
    Zeigt Fragen an und ermöglicht Beantwortung
    """
    
    def __init__(self, parent: tk.Widget, event_bus: Optional[EventBus] = None, theme_mode: str = 'cyber', font_size: int = 10, single_choice_mode: bool = True, keybindings: dict = None):
        self.parent = parent
        self.event_bus = event_bus
        self.theme_mode = theme_mode
        self.font_size = font_size
        self.single_choice_mode = single_choice_mode
        
        self.current_question: Optional[Question] = None
        self.selected_answers: list = []
        
        # Keybindings (Standard-Werte falls nicht übergeben)
        self.keybindings = keybindings or self._get_default_keybindings()
        
        # Text-Highlighter (wird nach UI-Setup initialisiert)
        self.text_highlighter = None
        
        # Highlight-Animation
        self.highlight_after_id = None
        
        # Callbacks
        self.on_answer_submit: Optional[Callable] = None
        self.on_next_question: Optional[Callable] = None
        self.on_prev_question: Optional[Callable] = None
        self.on_jump_to_question: Optional[Callable] = None
        self.on_filter_changed: Optional[Callable] = None
        self.on_random_changed: Optional[Callable] = None
        self.on_shuffle_changed: Optional[Callable] = None
        self.on_favorite_clicked: Optional[Callable] = None
        self.on_save_highlights: Optional[Callable] = None
        self.on_edit_question: Optional[Callable] = None
        
        # Füge Callback-Methoden hinzu
        self._add_callback_methods()
        
        self.setup_ui()
        
        # Binde Keyboard-Events
        self._setup_keyboard_bindings()
    
    def _add_callback_methods(self):
        """Fügt Callback-Methoden zur View hinzu"""
        def _on_prev_clicked():
            if self.on_prev_question:
                self.on_prev_question()
        
        def _on_next_clicked():
            if self.on_next_question:
                self.on_next_question()
        
        def _on_submit_clicked():
            if self.on_answer_submit:
                self.on_answer_submit(self.selected_answers)
        
        def _on_filter_radio_changed():
            if self.on_filter_changed and hasattr(self, 'filter_var'):
                self.on_filter_changed(self.filter_var.get())
        
        def _on_random_checkbox_changed():
            if self.on_random_changed and hasattr(self, 'random_var'):
                self.on_random_changed(self.random_var.get())
        
        def _on_shuffle_checkbox_changed():
            if self.on_shuffle_changed and hasattr(self, 'shuffle_var'):
                self.on_shuffle_changed(self.shuffle_var.get())
        
        def _on_favorite_button_clicked():
            if self.on_favorite_clicked:
                self.on_favorite_clicked()
        
        def _on_edit_button_clicked():
            if self.on_edit_question and self.current_question:
                self.on_edit_question(self.current_question)
        
        # Binde Methoden an self
        self._on_prev_clicked = _on_prev_clicked
        self._on_next_clicked = _on_next_clicked
        self._on_submit_clicked = _on_submit_clicked
        self._on_filter_changed = _on_filter_radio_changed
        self._on_random_changed = _on_random_checkbox_changed
        self._on_shuffle_changed = _on_shuffle_checkbox_changed
        self._on_favorite_clicked = _on_favorite_button_clicked
        self._on_edit_clicked = _on_edit_button_clicked
    
    def _get_default_keybindings(self):
        """Gibt Standard-Keybindings zurück"""
        return {
            'option_1': '1',
            'option_2': '2',
            'option_3': '3',
            'option_4': '4',
            'option_5': '5',
            'option_6': '6',
            'option_7': '7',
            'option_8': '8',
            'submit_answer': 'Return',
            'next_question': 'Right',
            'prev_question': 'Left',
            'jump_to_question': 'j',
            'show_explanation': 'e'
        }
    
    def _setup_keyboard_bindings(self):
        """Richtet Keyboard-Bindings ein"""
        # Hole Root-Window
        root = self.parent.winfo_toplevel()
        
        # Binde an Root-Window (funktioniert global)
        root.bind('<Key>', self._on_key_press)
    
    def _on_key_press(self, event):
        """Handler für Tastatur-Events"""
        key = event.keysym
        
        if not self.current_question:
            return
        
        # Optionen 1-8
        for i in range(1, 9):
            if key == self.keybindings.get(f'option_{i}'):
                self._select_option_by_index(i - 1)
                return
        
        # Submit
        if key == self.keybindings.get('submit_answer'):
            self._on_submit_clicked()
            return
        
        # Navigation
        if key == self.keybindings.get('next_question'):
            self._on_next_clicked()
            return
        
        if key == self.keybindings.get('prev_question'):
            self._on_prev_clicked()
            return
        
        # Jump to question
        if key.lower() == self.keybindings.get('jump_to_question', '').lower():
            self._on_jump_clicked()
            return
        
        # Show explanation
        if key.lower() == self.keybindings.get('show_explanation', '').lower():
            if hasattr(self, 'explanation_text') and self.current_question:
                # Scroll zu Explanation
                self.explanation_text.see('1.0')
            return
    
    def _select_option_by_index(self, index: int):
        """Wählt Option per Index aus (mit visuellem Feedback)"""
        if not self.current_question or index >= len(self.option_checkboxes):
            return
        
        var = self.option_vars[index]
        
        # Single-Choice-Modus
        if self.single_choice_mode and len(self.current_question.correct_answers) == 1:
            # Deaktiviere alle anderen
            for i, v in enumerate(self.option_vars):
                if i != index:
                    v.set(False)
            # Toggle aktuelle Option
            var.set(not var.get())
        else:
            # Multi-Choice: Toggle
            var.set(not var.get())
        
        # Aktualisiere selected_answers
        self._on_option_changed(index)
    
    def _on_filter_mode_changed(self, event=None):
        """Callback für Dropdown-Änderung"""
        selection = self.filter_mode_var.get()
        
        # Setze Filter und Modi basierend auf Auswahl
        if selection == 'Alle Fragen':
            self.filter_var.set('all')
            self.random_var.set(False)
            self.shuffle_var.set(False)
        elif selection == '⭐ Favoriten':
            self.filter_var.set('favorites')
            self.random_var.set(False)
            self.shuffle_var.set(False)
        elif selection == '❌ Falsch beantwortet':
            self.filter_var.set('wrong')
            self.random_var.set(False)
            self.shuffle_var.set(False)
        elif selection == '⚠️ Schwachstellen':
            self.filter_var.set('weak')
            self.random_var.set(False)
            self.shuffle_var.set(False)
        elif selection == '❓ Unbeantwortet':
            self.filter_var.set('unanswered')
            self.random_var.set(False)
            self.shuffle_var.set(False)
        elif selection == '🎲 Zufällige Reihenfolge':
            self.filter_var.set('all')
            self.random_var.set(True)
            self.shuffle_var.set(False)
        elif selection == '🔀 Antworten mischen':
            self.filter_var.set('all')
            self.random_var.set(False)
            self.shuffle_var.set(True)
        elif selection == '🎲 Zufällig + 🔀 Mischen':
            self.filter_var.set('all')
            self.random_var.set(True)
            self.shuffle_var.set(True)
        
        # Trigger Callbacks
        if self.on_filter_changed:
            self.on_filter_changed(self.filter_var.get())
        if self.on_random_changed:
            self.on_random_changed(self.random_var.get())
        if self.on_shuffle_changed:
            self.on_shuffle_changed(self.shuffle_var.get())
    
    def setup_ui(self):
        """Erstellt die UI-Komponenten"""
        # Erstelle Styles für farbige Checkboxen mit aktueller Schriftgröße
        style = ttk.Style()
        style.configure("Green.TCheckbutton", foreground="green", font=("Consolas", self.font_size, "bold"))
        style.configure("Red.TCheckbutton", foreground="red", font=("Consolas", self.font_size, "bold"))
        
        self.main_frame = ttk.Frame(self.parent)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self._create_filter_section()
        self._create_question_section()
        self._create_options_section()
        self._create_navigation_section()
        self._create_progress_section()
    
    def _create_progress_section(self):
        """Erstellt den Fortschritts-Bereich (unten zwischen Navigation und Menüband)"""
        progress_frame = ttk.LabelFrame(self.main_frame, text="Fortschritt & Statistik", padding=10)
        progress_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Erste Zeile: Frage + Score
        row1 = ttk.Frame(progress_frame)
        row1.pack(fill=tk.X, pady=2)
        
        self.progress_label = ttk.Label(row1, text="Frage 0/0")
        self.progress_label.pack(side=tk.LEFT)
        
        self.score_label = ttk.Label(row1, text="Score: 0/0 (0%)")
        self.score_label.pack(side=tk.RIGHT)
        
        # Zweite Zeile: Unbeantwortet + Session-Zeit
        row2 = ttk.Frame(progress_frame)
        row2.pack(fill=tk.X, pady=2)
        
        self.unanswered_label = ttk.Label(row2, text="Unbeantwortet: 0", foreground="#FFA500")
        self.unanswered_label.pack(side=tk.LEFT)
        
        self.session_time_label = ttk.Label(row2, text="Zeit: 0:00", foreground="#00D9FF")
        self.session_time_label.pack(side=tk.RIGHT)
        
        # Session-Zeit-Tracking
        self.session_start_time = None
        self.session_timer_id = None
    
    def _create_question_section(self):
        """Erstellt den Fragen-Bereich"""
        # Lade Theme für Farben
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme_mode)
        
        # Header-Zeile ÜBER dem LabelFrame mit Frage-Label links und Filter & Modi rechts
        header_row = ttk.Frame(self.main_frame)
        header_row.pack(fill=tk.X, pady=0)
        
        # Frage-Label links (wird dynamisch aktualisiert)
        self.question_header_label = ttk.Label(
            header_row,
            text="Frage",
            font=("Consolas", self.font_size, "bold")
        )
        self.question_header_label.pack(side=tk.LEFT)
        
        # Filter & Modi Dropdown rechts
        self.filter_mode_var = tk.StringVar(value='Alle Fragen')
        self.filter_mode_combo = ttk.Combobox(
            header_row,
            textvariable=self.filter_mode_var,
            state='readonly',
            width=25
        )
        self.filter_mode_combo['values'] = (
            'Alle Fragen',
            '⭐ Favoriten',
            '❌ Falsch beantwortet',
            '⚠️ Schwachstellen',
            '❓ Unbeantwortet',
            '🎲 Zufällige Reihenfolge',
            '🔀 Antworten mischen',
            '🎲 Zufällig + 🔀 Mischen'
        )
        self.filter_mode_combo.current(0)
        self.filter_mode_combo.bind('<<ComboboxSelected>>', self._on_filter_mode_changed)
        self.filter_mode_combo.pack(side=tk.RIGHT, padx=5)
        
        # Label "Filter & Modi:" rechts neben Dropdown
        ttk.Label(header_row, text="Filter & Modi:").pack(side=tk.RIGHT, padx=(0, 0))
        
        # Frage-Frame OHNE Text im Header - Spalt zu Antworten (nur Rahmen)
        self.question_frame = ttk.LabelFrame(self.main_frame, text="", padding=(5, -15, 5, 5))
        self.question_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Frage-Text
        bg_color = theme.colors['bg_primary']
        fg_color = theme.colors['text_primary']
        
        self.question_text = tk.Text(
            self.question_frame,
            wrap=tk.WORD,
            height=6,
            font=('Consolas', self.font_size),
            state=tk.DISABLED,
            bg=bg_color,
            fg=fg_color,
            insertbackground=fg_color,
            relief=tk.SUNKEN,
            borderwidth=1
        )
        self.question_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Initialisiere TextHighlighter für Rechtsklick-Markierung
        from src.controllers.highlight_controller import TextHighlighter
        self.text_highlighter = TextHighlighter(
            self.question_text,
            on_change_callback=self.save_highlights,
            on_edit_question_callback=self._on_edit_question
        )
        # KEIN Auto-Save - Speicherung erfolgt nur beim Fragewechsel
        
        # Screenshot-Bereich (wird bei Bedarf angezeigt)
        self.screenshot_frame = ttk.Frame(self.question_frame)
        self.screenshot_label = ttk.Label(self.screenshot_frame, text="")
        self.screenshot_label.pack(pady=5)
        
        # Merksatz-Bereich (wird bei Bedarf angezeigt)
        self.merksatz_frame = ttk.LabelFrame(self.question_frame, text="💡 MERKSATZ", padding=5)
        
        # Verwende Theme-Farben
        merksatz_bg = theme.colors['bg_tertiary']
        merksatz_fg = theme.colors['accent_warning']
        
        self.merksatz_text = tk.Text(
            self.merksatz_frame,
            wrap=tk.WORD,
            height=2,
            font=('Consolas', 9, "italic"),
            state=tk.DISABLED,
            bg=merksatz_bg,
            fg=merksatz_fg,
            relief=tk.FLAT,
            borderwidth=0
        )
        self.merksatz_text.pack(fill=tk.X, padx=5, pady=5)
        
        # Explanation-Bereich (wird nur nach Antwort-Prüfung angezeigt)
        # WICHTIG: Parent ist main_frame, nicht question_frame, damit es nach Antworten erscheint
        self.explanation_container = ttk.Frame(self.main_frame)
        
        # Explanation-Frame mit Checkbox im Header
        explanation_header = ttk.Frame(self.explanation_container)
        explanation_header.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(explanation_header, text="Explanation", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        
        # Toggle-Checkbox (weißer Punkt wie im Screenshot)
        self.explanation_toggle_var = tk.BooleanVar(value=True)
        self.explanation_toggle_checkbox = ttk.Checkbutton(
            explanation_header,
            variable=self.explanation_toggle_var,
            command=self._toggle_explanation
        )
        self.explanation_toggle_checkbox.pack(side=tk.RIGHT)
        
        # Explanation-Text-Frame
        self.explanation_frame = ttk.Frame(self.explanation_container, relief=tk.SUNKEN, borderwidth=1)
        
        explanation_bg = theme.colors['bg_primary']
        explanation_fg = theme.colors['text_primary']
        
        self.explanation_text = tk.Text(
            self.explanation_frame,
            wrap=tk.WORD,
            height=4,
            font=('Consolas', self.font_size),
            state=tk.DISABLED,
            bg=explanation_bg,
            fg=explanation_fg,
            relief=tk.FLAT,
            borderwidth=0
        )
        self.explanation_text.pack(fill=tk.X, padx=5, pady=5)
        
        # Status: Explanation wurde beantwortet (dann darf sie angezeigt werden)
        self.explanation_answered = False
    
    def _create_options_section(self):
        """Erstellt den Antwort-Optionen-Bereich"""
        # Lade Theme für Farben
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme_mode)
        
        # Container LabelFrame ohne Text
        self.options_container = ttk.LabelFrame(self.main_frame, text="", padding=(5, -15, 5, 5))
        self.options_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Innerer Frame mit dunklem Hintergrund und Rahmen
        self.options_frame = tk.Frame(
            self.options_container,
            bg=theme.colors['bg_primary'],
            relief=tk.SUNKEN,
            borderwidth=1
        )
        self.options_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.option_vars = []
        self.option_checkboxes = []
    
    def _create_filter_section(self):
        """Erstellt den Filter-Bereich (jetzt als Dropdown im Question-Header)"""
        # Filter-Variablen für Kompatibilität
        self.filter_var = tk.StringVar(value='all')
        self.random_var = tk.BooleanVar(value=False)
        self.shuffle_var = tk.BooleanVar(value=False)
    
    def _create_navigation_section(self):
        """Erstellt die Navigation"""
        nav_frame = ttk.Frame(self.main_frame)
        nav_frame.pack(fill=tk.X, pady=10)
        
        # Button-Frame links
        button_frame = ttk.Frame(nav_frame)
        button_frame.pack(side=tk.LEFT)
        
        self.prev_button = ttk.Button(button_frame, text="◀ Zurück", command=self._on_prev_clicked)
        self.prev_button.pack(side=tk.LEFT, padx=5)
        
        self.submit_button = ttk.Button(button_frame, text="Antwort prüfen", command=self._on_submit_clicked, style="Accent.TButton")
        self.submit_button.pack(side=tk.LEFT, padx=5)
        
        self.next_button = ttk.Button(button_frame, text="Weiter ▶", command=self._on_next_clicked)
        self.next_button.pack(side=tk.LEFT, padx=5)
        
        self.favorite_button = ttk.Button(button_frame, text="☆ Favorit", command=self._on_favorite_clicked)
        self.favorite_button.pack(side=tk.LEFT, padx=5)
        
        self.edit_button = ttk.Button(button_frame, text="✏️ Bearbeiten", command=self._on_edit_clicked)
        self.edit_button.pack(side=tk.LEFT, padx=5)
        
        # Sprung zu Frage
        ttk.Label(button_frame, text="Gehe zu Frage:", font=("Consolas", self.font_size)).pack(side=tk.LEFT, padx=(20, 5))
        self.jump_entry = ttk.Entry(button_frame, width=5, state='normal')
        self.jump_entry.pack(side=tk.LEFT, padx=5)
        self.jump_entry.bind('<Return>', lambda e: self._on_jump_clicked())
        self.jump_entry.config(takefocus=True)
        
        self.jump_button = ttk.Button(
            button_frame,
            text="→",
            command=self._on_jump_clicked,
            width=3
        )
        self.jump_button.pack(side=tk.LEFT, padx=5)
        
        # Result-Frame rechts mit Hintergrund für bessere Sichtbarkeit
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme_mode)
        result_frame = tk.Frame(nav_frame, bg=theme.colors['bg_primary'], relief=tk.SUNKEN, borderwidth=1)
        result_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(20, 0))
        
        self.result_label = tk.Label(
            result_frame, 
            text="", 
            font=("Consolas", self.font_size, "bold"),
            anchor=tk.W,
            padx=10,
            pady=5,
            bg=theme.colors['bg_primary'],
            fg=theme.colors['text_primary']
        )
        self.result_label.pack(fill=tk.BOTH, expand=True)
    
    def display_question(self, question: Question):
        """
        Zeigt eine Frage an
        
        Args:
            question: Die anzuzeigende Frage
        """
        self.current_question = question
        self.selected_answers.clear()
        
        # Aktualisiere Header-Label mit Fragennummer
        header_text = f"Frage {question.question_number}"
        if question.has_screenshot:
            header_text = f"📷 {header_text}"
        self.question_header_label.config(text=header_text)
        
        # Frage-Text OHNE Fragennummer (nur der eigentliche Fragetext)
        question_text = question.question_text
        
        self.question_text.config(state=tk.NORMAL)
        self.question_text.delete(1.0, tk.END)
        self.question_text.insert(1.0, question_text)
        self.question_text.config(state=tk.DISABLED)
        
        # Screenshot anzeigen falls vorhanden
        self._display_screenshot(question)
        
        # Merksatz anzeigen falls vorhanden
        self._display_merksatz(question)
        
        # Explanation laden (aber initial versteckt)
        self._display_explanation(question)
        
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        self.option_vars.clear()
        self.option_checkboxes.clear()
        
        for i, option in enumerate(question.options):
            var = tk.BooleanVar()
            self.option_vars.append(var)
            
            cb = ttk.Checkbutton(
                self.options_frame,
                text=f"{option.id}) {option.text}",
                variable=var,
                command=lambda idx=i: self._on_option_changed(idx)
            )
            cb.pack(anchor=tk.W, pady=2)
            self.option_checkboxes.append(cb)
        
        self.result_label.config(text="")
    
    def update_progress(self, current: int, total: int):
        """
        Aktualisiert die Fortschritts-Anzeige
        
        Args:
            current: Aktuelle Frage (1-basiert)
            total: Gesamt-Anzahl Fragen
        """
        self.progress_label.config(text=f"Frage {current}/{total}")
    
    def update_score(self, correct: int, total: int, accuracy: float):
        """
        Aktualisiert die Score-Anzeige
        
        Args:
            correct: Anzahl richtiger Antworten
            total: Gesamt-Anzahl Fragen
            accuracy: Genauigkeit in Prozent
        """
        self.score_label.config(text=f"Score: {correct}/{total} ({accuracy:.1f}%)")
    
    def update_unanswered_count(self, unanswered: int):
        """
        Aktualisiert den Unbeantwortet-Zähler
        
        Args:
            unanswered: Anzahl unbeantworteter Fragen
        """
        self.unanswered_label.config(text=f"Unbeantwortet: {unanswered}")
    
    def start_session_timer(self):
        """Startet den Session-Timer"""
        import time
        self.session_start_time = time.time()
        self.session_timer_id = None
        self._update_session_time()
    
    def _update_session_time(self):
        """Aktualisiert die Session-Zeit-Anzeige"""
        if self.session_start_time is None:
            return
        
        # Prüfe ob Label noch existiert
        try:
            if not self.session_time_label.winfo_exists():
                return
        except:
            return
        
        import time
        elapsed = int(time.time() - self.session_start_time)
        minutes = elapsed // 60
        seconds = elapsed % 60
        
        try:
            self.session_time_label.config(text=f"Zeit: {minutes}:{seconds:02d}")
            # Aktualisiere jede Sekunde - verwende Root-Fenster für after()
            root = self.parent.winfo_toplevel()
            self.session_timer_id = root.after(1000, self._update_session_time)
        except Exception as e:
            # Label wurde zerstört, stoppe Timer
            print(f"Timer-Fehler: {e}")
            self.session_timer_id = None
    
    def stop_session_timer(self):
        """Stoppt den Session-Timer"""
        if self.session_timer_id:
            try:
                root = self.parent.winfo_toplevel()
                root.after_cancel(self.session_timer_id)
            except:
                pass
            self.session_timer_id = None
    
    def load_highlights(self, highlights_data):
        """Lädt Markierungen für die aktuelle Frage"""
        if self.text_highlighter:
            # Lade Markierungen (werden visuell angezeigt, aber NICHT in highlights-Liste gespeichert)
            self.text_highlighter.apply_highlights_from_data(highlights_data)
    
    def save_highlights(self):
        """Speichert ALLE aktuellen Markierungen (aus Tags, nicht aus Liste)"""
        if self.text_highlighter and self.current_question and self.on_save_highlights:
            # Sammle ALLE Markierungen aus den Tags im Text-Widget
            all_highlights = self.text_highlighter.get_all_highlights_from_tags()
            print(f"[SAVE] Speichere {len(all_highlights)} Markierungen für Frage {self.current_question.id}")
            self.on_save_highlights(self.current_question.id, all_highlights)
    
    def show_result(self, is_correct: bool, correct_answers: list):
        """
        Zeigt das Ergebnis einer Antwort
        
        Args:
            is_correct: Ob die Antwort korrekt war
            correct_answers: Die korrekten Antworten
        """
        # Färbe die Antwortoptionen direkt ein
        if self.current_question:
            for i, option in enumerate(self.current_question.options):
                checkbox = self.option_checkboxes[i]
                
                # Prüfe ob diese Option richtig ist
                is_correct_option = option.id in correct_answers
                # Prüfe ob diese Option gewählt wurde
                is_selected = self.option_vars[i].get()
                
                if is_correct_option:
                    # Richtige Antwort -> Grün
                    checkbox.config(
                        style="Green.TCheckbutton",
                        text=f"✓ {option.id}) {option.text}"
                    )
                elif is_selected and not is_correct_option:
                    # Falsch gewählt -> Rot
                    checkbox.config(
                        style="Red.TCheckbutton",
                        text=f"✗ {option.id}) {option.text}"
                    )
        
        # Zeige auch Gesamt-Feedback
        if is_correct:
            text = "✓ Richtig!"
            color = "green"
        else:
            correct_text = ", ".join(correct_answers)
            text = f"✗ Falsch! Richtige Antwort(en): {correct_text}"
            color = "red"
        
        self.result_label.config(text=text, foreground=color)
        self.result_label.update_idletasks()
        
        # Zeige Explanation nach Antwort-Prüfung (falls vorhanden)
        if self.current_question and self.current_question.explanation:
            self.explanation_answered = True
            # Pack NACH options_container (nicht options_frame!)
            self.explanation_container.pack(fill=tk.X, pady=5, after=self.options_container)
            if self.explanation_toggle_var.get():
                self.explanation_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
    
    def show_result_minimal(self, is_correct: bool):
        """
        Zeigt nur Richtig/Falsch ohne Details (für Exam-Modus ohne Allow Viewing Answers)
        Keine Einfärbung der Optionen, keine Explanation
        """
        if is_correct:
            text = "✓ Richtig!"
            color = "green"
        else:
            text = "✗ Falsch!"
            color = "red"
        
        self.result_label.config(text=text, foreground=color)
        self.result_label.update_idletasks()
    
    def clear_result(self):
        """Löscht die Ergebnis-Anzeige"""
        self.result_label.config(text="")
        
        # Verstecke Explanation
        self.explanation_container.pack_forget()
        self.explanation_answered = False
        
        # Setze Checkbox-Farben zurück
        if self.current_question:
            for i, option in enumerate(self.current_question.options):
                if i < len(self.option_checkboxes):
                    checkbox = self.option_checkboxes[i]
                    checkbox.config(
                        style="TCheckbutton",
                        text=f"{option.id}) {option.text}"
                    )
    
    def enable_navigation(self, prev: bool = True, next: bool = True):
        """
        Aktiviert/Deaktiviert Navigation-Buttons
        
        Args:
            prev: Ob "Zurück" aktiviert sein soll
            next: Ob "Weiter" aktiviert sein soll
        """
        self.prev_button.config(state=tk.NORMAL if prev else tk.DISABLED)
        self.next_button.config(state=tk.NORMAL if next else tk.DISABLED)
    
    def _on_option_changed(self, clicked_index):
        """Callback wenn Option geändert wird
        
        Args:
            clicked_index: Index der angeklickten Option
        """
        # Single-Choice-Modus: Bei Fragen mit nur 1 richtiger Antwort nur 1 Option wählbar
        if self.single_choice_mode and self.current_question:
            # Prüfe ob Frage nur 1 richtige Antwort hat
            if len(self.current_question.correct_answers) == 1:
                # Wenn die angeklickte Option jetzt aktiviert ist (wurde gerade angeklickt)
                if self.option_vars[clicked_index].get():
                    # Deaktiviere alle anderen Optionen
                    for i, var in enumerate(self.option_vars):
                        if i != clicked_index:
                            var.set(False)
        
        # Aktualisiere selected_answers Liste
        self.selected_answers.clear()
        for i, var in enumerate(self.option_vars):
            if var.get():
                option_id = self.current_question.options[i].id
                self.selected_answers.append(option_id)
    
    def _on_submit_clicked(self):
        """Callback für Submit-Button"""
        # Hole Antworten direkt aus Checkboxen (robuster)
        answers = []
        if self.current_question:
            for i, var in enumerate(self.option_vars):
                if var.get():
                    option = self.current_question.options[i]
                    answers.append(option.id)
            
            # Erlaube auch leere Antworten (keine Auswahl = bewusst falsch)
            if self.on_answer_submit:
                self.on_answer_submit(answers)
    
    def _on_next_clicked(self):
        """Callback für Next-Button"""
        if self.on_next_question:
            self.on_next_question()
    
    def _on_previous_clicked(self):
        """Callback für Previous-Button"""
        if self.on_previous_question:
            self.on_previous_question()
    
    def _on_jump_clicked(self):
        """Callback für Jump-Button"""
        try:
            question_num = int(self.jump_entry.get())
            if question_num > 0 and self.on_jump_to_question:
                self.on_jump_to_question(question_num)
                self.jump_entry.delete(0, tk.END)
        except ValueError:
            from tkinter import messagebox
            messagebox.showwarning("Ungültige Eingabe", "Bitte gib eine gültige Fragennummer ein.")
    
    def _display_screenshot(self, question: Question):
        """Zeigt Screenshots als klickbare Thumbnails"""
        import os
        from PIL import Image, ImageTk
        
        # Verstecke Screenshot-Frame zunächst
        self.screenshot_frame.pack_forget()
        
        # Lösche alte Screenshot-Labels
        for widget in self.screenshot_frame.winfo_children():
            widget.destroy()
        
        if not question.has_screenshot:
            return
        
        # Verwende get_data_path für EXE-Kompatibilität
        import sys
        if getattr(sys, 'frozen', False):
            screenshots_dir = os.path.join(os.path.dirname(sys.executable), "screenshots")
        else:
            screenshots_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                "screenshots"
            )
        
        screenshot_count = getattr(question, 'screenshot_count', 1)
        screenshots_found = []
        
        # Finde alle Screenshots für diese Frage
        for i in range(screenshot_count):
            screenshot_path = os.path.join(screenshots_dir, f"question_{question.id}_{i+1}.png")
            if os.path.exists(screenshot_path):
                screenshots_found.append(screenshot_path)
        
        if not screenshots_found:
            return
        
        # Container für Thumbnails - verwende Theme-Farben
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme_mode)
        
        thumbnails_frame = tk.Frame(self.screenshot_frame, bg=theme.colors['bg_primary'])
        thumbnails_frame.pack(fill=tk.X, pady=5)
        
        try:
            for idx, screenshot_path in enumerate(screenshots_found):
                # Lade Bild
                img = Image.open(screenshot_path)
                
                # Erstelle Thumbnail (klein, 150x100)
                thumb = img.copy()
                thumb.thumbnail((150, 100), Image.Resampling.LANCZOS)
                
                # Konvertiere für Tkinter
                photo = ImageTk.PhotoImage(thumb)
                
                # Container für einzelnes Thumbnail
                thumb_container = tk.Frame(thumbnails_frame, bg=theme.colors['bg_primary'])
                thumb_container.pack(side=tk.LEFT, padx=5)
                
                # Label mit Bild
                img_label = tk.Label(thumb_container, image=photo, cursor="hand2", bg=theme.colors['bg_primary'])
                img_label.image = photo  # Referenz behalten
                img_label.pack()
                
                # Nummer unter Thumbnail
                tk.Label(thumb_container, text=f"Screenshot {idx+1}", 
                        bg=theme.colors['bg_primary'], fg=theme.colors['text_primary'],
                        font=("Consolas", 8)).pack()
                
                # Klick-Event zum Öffnen in neuem Fenster
                img_label.bind("<Button-1>", lambda e, path=screenshot_path: self._open_screenshot_window(path))
            
            # Zeige Screenshot-Frame
            self.screenshot_frame.pack(fill=tk.X, pady=5)
            
        except Exception as e:
            print(f"Fehler beim Laden der Screenshots: {e}")
    
    def _open_screenshot_window(self, image_path):
        """Öffnet Screenshot in separatem, vergrößerbarem Fenster"""
        from PIL import Image, ImageTk
        
        # Neues Fenster erstellen
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme_mode)
        
        window = tk.Toplevel(self.parent)
        window.title("Screenshot")
        window.configure(bg=theme.colors['bg_primary'])
        
        # Dunkle Titelleiste
        try:
            import ctypes
            window.update()
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
            if hwnd == 0:
                hwnd = window.winfo_id()
            value = ctypes.c_int(2)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, 
                ctypes.byref(value), ctypes.sizeof(value))
        except:
            pass
        
        # Canvas mit Scrollbars
        canvas = tk.Canvas(window, bg='#0a0e27', highlightthickness=0)
        h_scrollbar = ttk.Scrollbar(window, orient="horizontal", command=canvas.xview)
        v_scrollbar = ttk.Scrollbar(window, orient="vertical", command=canvas.yview)
        
        canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        
        # Pack scrollbars und canvas
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Lade Bild in voller Größe
        img = Image.open(image_path)
        photo = ImageTk.PhotoImage(img)
        
        # Zeige Bild auf Canvas
        canvas.create_image(0, 0, anchor="nw", image=photo)
        canvas.image = photo  # Referenz behalten
        
        # Scroll-Region setzen
        canvas.configure(scrollregion=canvas.bbox("all"))
        
        # Fenster-Größe basierend auf Bild (max 800x600)
        width = min(img.width + 20, 800)
        height = min(img.height + 60, 600)
        window.geometry(f"{width}x{height}")
        
        # Zentriere Fenster
        window.update_idletasks()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f"+{x}+{y}")
    
    def _display_merksatz(self, question: Question):
        """Zeigt Merksatz falls vorhanden"""
        # Verstecke Merksatz-Frame zunächst
        self.merksatz_frame.pack_forget()
        
        if question.merksatz:
            self.merksatz_text.config(state=tk.NORMAL)
            self.merksatz_text.delete(1.0, tk.END)
            self.merksatz_text.insert(1.0, question.merksatz)
            self.merksatz_text.config(state=tk.DISABLED)
            
            # Zeige Merksatz-Frame
            self.merksatz_frame.pack(fill=tk.X, pady=5)
    
    def _display_explanation(self, question: Question):
        """Lädt Explanation (wird erst nach Antwort-Prüfung angezeigt)"""
        # Verstecke Container initial (wird erst nach Antwort-Prüfung gezeigt)
        self.explanation_container.pack_forget()
        self.explanation_frame.pack_forget()
        self.explanation_answered = False
        self.explanation_toggle_var.set(True)
        
        if question.explanation:
            # Lade Explanation-Text
            self.explanation_text.config(state=tk.NORMAL)
            self.explanation_text.delete(1.0, tk.END)
            self.explanation_text.insert(1.0, question.explanation)
            self.explanation_text.config(state=tk.DISABLED)
    
    def _toggle_explanation(self):
        """Blendet Explanation-Text ein/aus (nur wenn Frage beantwortet wurde)"""
        if not self.explanation_answered:
            return
        
        if self.explanation_toggle_var.get():
            # Zeige Explanation-Text
            self.explanation_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        else:
            # Verstecke Explanation-Text
            self.explanation_frame.pack_forget()
    
    def bind_events(self):
        """Bindet Event-Handler"""
        pass
    
    def _on_filter_changed(self):
        """Callback für Filter-Änderung"""
        if self.on_filter_changed:
            self.on_filter_changed(self.filter_var.get())
    
    def _on_random_changed(self):
        """Callback für Random-Modus"""
        if self.on_random_changed:
            self.on_random_changed(self.random_var.get())
    
    def _on_shuffle_changed(self):
        """Callback für Shuffle-Modus"""
        if self.on_shuffle_changed:
            self.on_shuffle_changed(self.shuffle_var.get())
    
    def _on_favorite_clicked(self):
        """Callback für Favoriten-Button"""
        if self.on_favorite_clicked:
            self.on_favorite_clicked()
    
    def update_favorite_button(self, is_favorite: bool):
        """Aktualisiert Favoriten-Button"""
        if is_favorite:
            self.favorite_button.config(text="★ Favorit")
        else:
            self.favorite_button.config(text="☆ Favorit")
    
    def update_view(self, data: dict):
        """
        Aktualisiert die View mit neuen Daten
        
        Args:
            data: Dictionary mit Update-Daten
        """
        if 'question' in data:
            self.display_question(data['question'])
        
        if 'progress' in data:
            prog = data['progress']
            self.update_progress(prog['current'], prog['total'])
        
        if 'score' in data:
            score = data['score']
            self.update_score(score['correct'], score['total'], score['accuracy'])
        
        if 'result' in data:
            result = data['result']
            self.show_result(result['is_correct'], result['correct_answers'])
    
    def _on_edit_question(self):
        """Öffnet Dialog zum Bearbeiten der aktuellen Frage"""
        if not self.current_question:
            return
        
        from src.views.question_edit_dialog import QuestionEditDialog
        
        def on_save(updated_question):
            """Callback wenn Frage gespeichert wird"""
            # Aktualisiere Anzeige
            self.display_question(updated_question)
            
            # Informiere Controller über Änderung (falls Callback vorhanden)
            if hasattr(self, 'on_question_updated') and self.on_question_updated:
                self.on_question_updated(updated_question)
        
        # Öffne Dialog mit Theme und Font-Size
        dialog = QuestionEditDialog(
            self.parent,
            self.current_question,
            on_save,
            theme_mode=self.theme_mode,
            font_size=self.font_size
        )
        self.parent.wait_window(dialog)
    
    def cleanup(self):
        """Räumt Ressourcen auf"""
        self.current_question = None
        self.selected_answers.clear()
        self.option_vars.clear()
        self.option_checkboxes.clear()
        self.stop_session_timer()
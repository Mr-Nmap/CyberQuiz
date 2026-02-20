"""
Memory View - UI für Memory-Spiel mit Frage-Antwort-Paaren
Karten sind immer aufgedeckt (Text sichtbar).
Bei langem Text erscheint eine Scrollbar in der Karte.
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Optional, Callable, Tuple
import random


class MemoryCard:
    """Repräsentiert eine einzelne Memory-Karte"""
    
    def __init__(self, card_id: int, pair_id: int, card_type: str, text: str):
        self.card_id = card_id
        self.pair_id = pair_id
        self.card_type = card_type  # 'question' oder 'answer'
        self.text = text
        self.is_selected = False
        self.is_matched = False
        self.frame: Optional[tk.Frame] = None
        self.text_widget: Optional[tk.Text] = None


class MemoryView:
    """View für das Memory-Spiel — Karten immer aufgedeckt"""
    
    # Grid-Konfigurationen: (Name, Paare, Spalten, Zeilen)
    GRID_SIZES = {
        'small': ('3×2 (3 Paare)', 3, 3, 2),
        'medium': ('4×3 (6 Paare)', 6, 4, 3),
        'large': ('5×4 (10 Paare)', 10, 5, 4),
    }
    
    def __init__(self, parent: tk.Widget, theme_mode: str = 'cyber'):
        self.parent = parent
        self.theme_mode = theme_mode
        
        self.cards: List[MemoryCard] = []
        self.first_card: Optional[MemoryCard] = None
        self.second_card: Optional[MemoryCard] = None
        self.is_checking = False
        self.matches_found = 0
        self.total_pairs = 0
        self.attempts = 0
        self.current_grid = 'medium'
        
        # Callbacks
        self.on_new_round: Optional[Callable] = None
        self.on_grid_changed: Optional[Callable] = None
        self.on_game_complete: Optional[Callable] = None
        
        self._set_theme_colors()
        self._setup_ui()
    
    def _set_theme_colors(self):
        """Setzt Theme-Farben"""
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme_mode)
        self.bg_primary = theme.colors['bg_primary']
        self.bg_secondary = theme.colors['bg_secondary']
        self.bg_tertiary = theme.colors['bg_tertiary']
        self.text_primary = theme.colors['text_primary']
        self.accent_primary = theme.colors['accent_primary']
        self.accent_success = theme.colors['accent_success']
        self.accent_error = theme.colors['accent_error']
        
        # Karten-Farben
        self.card_question_color = '#1a3a5c'  # Blau für Fragen
        self.card_answer_color = '#1a4a2c'    # Grün für Antworten
        self.card_selected_border = '#FFD700' # Gold für ausgewählte Karte
        self.card_matched_color = '#1a2a1a'   # Dunkles Grün für gefundene Paare
        self.card_text_color = '#FFFFFF'
    
    def _setup_ui(self):
        """Erstellt die UI"""
        self.main_frame = tk.Frame(self.parent, bg=self.bg_primary)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header mit Statistik und Grid-Auswahl
        self._create_header()
        
        # Grid-Bereich (scrollbar)
        self._create_grid_area()
        
        # Footer mit Buttons
        self._create_footer()
    
    def _create_header(self):
        """Erstellt den Header"""
        header_frame = tk.Frame(self.main_frame, bg=self.bg_primary)
        header_frame.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        # Titel
        tk.Label(
            header_frame, text="🧠 MEMORY",
            bg=self.bg_primary, fg=self.accent_primary,
            font=("Consolas", 16, "bold")
        ).pack(side=tk.LEFT)
        
        # Grid-Auswahl rechts
        grid_frame = tk.Frame(header_frame, bg=self.bg_primary)
        grid_frame.pack(side=tk.RIGHT)
        
        tk.Label(
            grid_frame, text="Grid:",
            bg=self.bg_primary, fg=self.text_primary,
            font=("Consolas", 10)
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        self.grid_var = tk.StringVar(value='medium')
        for key, (label, pairs, cols, rows) in self.GRID_SIZES.items():
            btn = tk.Radiobutton(
                grid_frame, text=label,
                variable=self.grid_var, value=key,
                command=self._on_grid_changed,
                bg=self.bg_primary, fg=self.text_primary,
                selectcolor=self.bg_secondary,
                activebackground=self.bg_primary,
                activeforeground=self.accent_primary,
                font=("Consolas", 9)
            )
            btn.pack(side=tk.LEFT, padx=3)
        
        # Statistik-Zeile
        stats_frame = tk.Frame(self.main_frame, bg=self.bg_secondary)
        stats_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        self.pairs_label = tk.Label(
            stats_frame, text="Paare: 0/0",
            bg=self.bg_secondary, fg=self.accent_success,
            font=("Consolas", 11, "bold"), padx=15, pady=8
        )
        self.pairs_label.pack(side=tk.LEFT)
        
        self.attempts_label = tk.Label(
            stats_frame, text="Versuche: 0",
            bg=self.bg_secondary, fg=self.text_primary,
            font=("Consolas", 11), padx=15, pady=8
        )
        self.attempts_label.pack(side=tk.LEFT)
        
        self.round_label = tk.Label(
            stats_frame, text="Runde: 1",
            bg=self.bg_secondary, fg=self.accent_primary,
            font=("Consolas", 11), padx=15, pady=8
        )
        self.round_label.pack(side=tk.RIGHT)
        
        # Legende
        legend_frame = tk.Frame(self.main_frame, bg=self.bg_primary)
        legend_frame.pack(fill=tk.X, padx=20, pady=(0, 5))
        
        tk.Label(
            legend_frame, text="■", fg=self.card_question_color,
            bg=self.bg_primary, font=("Consolas", 12)
        ).pack(side=tk.LEFT)
        tk.Label(
            legend_frame, text="= Frage",
            bg=self.bg_primary, fg=self.text_primary,
            font=("Consolas", 9)
        ).pack(side=tk.LEFT, padx=(2, 15))
        
        tk.Label(
            legend_frame, text="■", fg=self.card_answer_color,
            bg=self.bg_primary, font=("Consolas", 12)
        ).pack(side=tk.LEFT)
        tk.Label(
            legend_frame, text="= Antwort",
            bg=self.bg_primary, fg=self.text_primary,
            font=("Consolas", 9)
        ).pack(side=tk.LEFT, padx=(2, 0))
    
    def _create_grid_area(self):
        """Erstellt den scrollbaren Grid-Bereich"""
        self.grid_container = tk.Frame(self.main_frame, bg=self.bg_primary)
        self.grid_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Canvas + Scrollbar für den gesamten Grid-Bereich
        self.grid_canvas = tk.Canvas(self.grid_container, bg=self.bg_primary, highlightthickness=0)
        self.grid_scrollbar = ttk.Scrollbar(self.grid_container, orient=tk.VERTICAL, command=self.grid_canvas.yview)
        
        self.grid_canvas.configure(yscrollcommand=self._on_scroll_set)
        # Scrollbar wird NICHT sofort gepackt — nur bei Bedarf
        self.grid_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.grid_frame = tk.Frame(self.grid_canvas, bg=self.bg_primary)
        self.grid_canvas_window = self.grid_canvas.create_window((0, 0), window=self.grid_frame, anchor='nw')
        
        self.grid_frame.bind('<Configure>', self._on_grid_configure)
        self.grid_canvas.bind('<Configure>', self._on_canvas_configure)
        # Mausrad-Scrolling
        self.grid_canvas.bind_all('<MouseWheel>', lambda e: self.grid_canvas.yview_scroll(int(-1*(e.delta/120)), 'units'))
        
        self._scrollbar_visible = False
    
    def _on_scroll_set(self, first, last):
        """Zeigt/versteckt Scrollbar je nachdem ob Inhalt passt"""
        self.grid_scrollbar.set(first, last)
        if float(first) <= 0.0 and float(last) >= 1.0:
            # Alles sichtbar → Scrollbar ausblenden
            if self._scrollbar_visible:
                self.grid_scrollbar.pack_forget()
                self._scrollbar_visible = False
        else:
            # Inhalt überläuft → Scrollbar einblenden
            if not self._scrollbar_visible:
                self.grid_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
                self._scrollbar_visible = True
    
    def _on_grid_configure(self, event):
        """Aktualisiert Scroll-Region wenn Grid sich ändert"""
        self.grid_canvas.configure(scrollregion=self.grid_canvas.bbox('all'))
    
    def _on_canvas_configure(self, event):
        """Zentriert den Grid-Frame im Canvas"""
        canvas_width = event.width
        self.grid_canvas.itemconfig(self.grid_canvas_window, width=canvas_width)
    
    def _create_footer(self):
        """Erstellt den Footer"""
        footer_frame = tk.Frame(self.main_frame, bg=self.bg_primary)
        footer_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        self.new_round_btn = tk.Button(
            footer_frame, text="🔄 Neue Runde",
            command=self._on_new_round,
            bg=self.accent_primary, fg='#000000',
            activebackground=self.accent_success, activeforeground='#000000',
            relief=tk.FLAT, borderwidth=0,
            padx=20, pady=10, font=("Consolas", 11, "bold")
        )
        self.new_round_btn.pack(side=tk.LEFT, padx=5)
        
        self.hint_label = tk.Label(
            footer_frame, text="Finde die passenden Frage-Antwort-Paare!",
            bg=self.bg_primary, fg=self.text_primary,
            font=("Consolas", 10, "italic")
        )
        self.hint_label.pack(side=tk.RIGHT, padx=10)
    
    def setup_game(self, card_data: List[Tuple[str, str, int]]):
        """
        Richtet ein neues Spiel ein.
        
        Args:
            card_data: Liste von (frage_text, antwort_text, question_id) Tupeln
        """
        self.cards.clear()
        self.first_card = None
        self.second_card = None
        self.is_checking = False
        self.matches_found = 0
        self.attempts = 0
        self.total_pairs = len(card_data)
        
        # Erstelle Karten-Paare (getrennt: Fragen oben, Antworten unten)
        self.question_cards: List[MemoryCard] = []
        self.answer_cards: List[MemoryCard] = []
        card_id = 0
        for pair_id, (question_text, answer_text, q_id) in enumerate(card_data):
            # Frage-Karte
            q_card = MemoryCard(
                card_id=card_id, pair_id=pair_id,
                card_type='question', text=question_text
            )
            self.question_cards.append(q_card)
            self.cards.append(q_card)
            card_id += 1
            
            # Antwort-Karte
            a_card = MemoryCard(
                card_id=card_id, pair_id=pair_id,
                card_type='answer', text=answer_text
            )
            self.answer_cards.append(a_card)
            self.cards.append(a_card)
            card_id += 1
        
        # Mische Fragen und Antworten jeweils separat
        random.shuffle(self.question_cards)
        random.shuffle(self.answer_cards)
        
        # Erstelle Grid
        self._build_grid()
        self._update_stats()
    
    def _build_grid(self):
        """Baut das Karten-Grid auf — Fragen oben (groß), Antworten unten (kleiner)"""
        # Lösche altes Grid
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        
        _, _, cols, rows = self.GRID_SIZES[self.current_grid]
        num_pairs = len(self.question_cards)
        q_cols = cols  # Spalten für Fragen
        
        # === Fragen-Bereich (oben, große Karten) ===
        q_label = tk.Label(
            self.grid_frame, text="❓ FRAGEN",
            bg=self.bg_primary, fg=self.card_selected_border,
            font=("Consolas", 11, "bold"), anchor='w'
        )
        q_label.grid(row=0, column=0, columnspan=q_cols, sticky='w', padx=8, pady=(5, 2))
        
        for i, card in enumerate(self.question_cards):
            row = 1 + (i // q_cols)
            col = i % q_cols
            self._create_card_widget(card, row, col, is_question=True)
        
        # Berechne Zeilen für Fragen
        q_rows_count = 1 + ((num_pairs - 1) // q_cols) + 1  # +1 für Label
        
        # === Trennlinie ===
        separator_row = q_rows_count
        sep = tk.Frame(self.grid_frame, bg=self.accent_primary, height=2)
        sep.grid(row=separator_row, column=0, columnspan=q_cols, sticky='ew', padx=10, pady=8)
        
        # === Antworten-Bereich (unten, kleinere Karten) ===
        a_label = tk.Label(
            self.grid_frame, text="✅ ANTWORTEN",
            bg=self.bg_primary, fg=self.accent_success,
            font=("Consolas", 11, "bold"), anchor='w'
        )
        a_label.grid(row=separator_row + 1, column=0, columnspan=q_cols, sticky='w', padx=8, pady=(2, 2))
        
        for i, card in enumerate(self.answer_cards):
            row = separator_row + 2 + (i // q_cols)
            col = i % q_cols
            self._create_card_widget(card, row, col, is_question=False)
        
        # Grid-Spalten gleichmäßig verteilen
        for c in range(q_cols):
            self.grid_frame.columnconfigure(c, weight=1, minsize=180)
    
    def _create_card_widget(self, card: MemoryCard, row: int, col: int, is_question: bool):
        """Erstellt ein einzelnes Karten-Widget im Grid"""
        bg_color = self.card_question_color if is_question else self.card_answer_color
        prefix = "❓ " if is_question else "✅ "
        # Fragen: größer, Antworten: kompakter
        min_height = 5 if is_question else 3
        
        # Karten-Frame mit Rand (für Auswahl-Highlight)
        card_frame = tk.Frame(
            self.grid_frame, bg=bg_color,
            highlightbackground=self.bg_tertiary,
            highlightcolor=self.card_selected_border,
            highlightthickness=3, relief=tk.RAISED, borderwidth=1
        )
        card_frame.grid(row=row, column=col, padx=5, pady=4, sticky="nsew")
        card.frame = card_frame
        
        # Typ-Label oben
        type_label = tk.Label(
            card_frame,
            text=prefix + ("Frage" if is_question else "Antwort"),
            bg=bg_color, fg=self.card_selected_border if is_question else self.accent_success,
            font=("Consolas", 9, "bold"), anchor='w'
        )
        type_label.pack(fill=tk.X, padx=5, pady=(3, 0))
        
        # Text-Widget mit Scrollbar für langen Text
        text_container = tk.Frame(card_frame, bg=bg_color)
        text_container.pack(fill=tk.BOTH, expand=True, padx=3, pady=(2, 3))
        
        text_widget = tk.Text(
            text_container,
            wrap=tk.WORD,
            height=min_height,
            font=("Consolas", 9),
            bg=bg_color, fg=self.card_text_color,
            insertbackground=self.card_text_color,
            relief=tk.FLAT, borderwidth=0,
            cursor='hand2',
            padx=5, pady=3
        )
        
        # Scrollbar nur bei Bedarf
        scrollbar = ttk.Scrollbar(text_container, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        card.text_widget = text_widget
        
        # Text einfügen
        text_widget.insert('1.0', card.text)
        text_widget.config(state=tk.DISABLED)
        
        # Scrollbar nur anzeigen wenn Text zu lang
        def _check_scrollbar(tw=text_widget, sb=scrollbar):
            tw.update_idletasks()
            if tw.yview() != (0.0, 1.0):
                sb.pack(side=tk.RIGHT, fill=tk.Y)
        card_frame.after(100, _check_scrollbar)
        
        # Klick-Events auf Frame, Label und Text-Widget
        for w in [card_frame, type_label]:
            w.bind('<Button-1>', lambda e, c=card: self._on_card_clicked(c))
        text_widget.bind('<Button-1>', lambda e, c=card: self._on_card_clicked(c))
    
    def _on_card_clicked(self, card: MemoryCard):
        """Wird aufgerufen wenn eine Karte angeklickt wird"""
        # Ignoriere Klicks während Überprüfung oder auf bereits gematchte Karten
        if self.is_checking or card.is_matched:
            return
        
        # Wenn dieselbe Karte nochmal geklickt → Auswahl aufheben
        if card.is_selected:
            self._deselect_card(card)
            if self.first_card == card:
                self.first_card = None
            return
        
        if self.first_card is None:
            # Erste Karte auswählen
            self.first_card = card
            self._select_card(card)
        elif self.second_card is None and card != self.first_card:
            # Zweite Karte auswählen
            self.second_card = card
            self._select_card(card)
            self.attempts += 1
            self.is_checking = True
            
            # Prüfe ob Paar gefunden
            if self.first_card.pair_id == self.second_card.pair_id:
                # Paar gefunden!
                self.matches_found += 1
                self.main_frame.after(400, self._match_current_pair)
            else:
                # Kein Paar — nach kurzer Pause Auswahl aufheben
                self._update_stats()
                self.main_frame.after(1500, self._reset_selection)
    
    def _select_card(self, card: MemoryCard):
        """Hebt eine Karte visuell hervor (goldener Rand)"""
        card.is_selected = True
        if card.frame:
            card.frame.config(
                highlightbackground=self.card_selected_border,
                highlightthickness=4
            )
    
    def _deselect_card(self, card: MemoryCard):
        """Entfernt die visuelle Hervorhebung"""
        card.is_selected = False
        if card.frame:
            card.frame.config(
                highlightbackground=self.bg_tertiary,
                highlightthickness=3
            )
    
    def _match_current_pair(self):
        """Markiert das aktuelle Paar als gefunden"""
        if self.first_card:
            self._mark_matched(self.first_card)
        if self.second_card:
            self._mark_matched(self.second_card)
        self.first_card = None
        self.second_card = None
        self.is_checking = False
        self._update_stats()
        
        # Prüfe ob Spiel beendet
        if self.matches_found == self.total_pairs:
            self._on_game_complete()
    
    def _mark_matched(self, card: MemoryCard):
        """Markiert eine Karte als gefunden (ausgegraut)"""
        card.is_matched = True
        card.is_selected = False
        if card.frame:
            card.frame.config(
                highlightbackground=self.accent_success,
                highlightthickness=3,
                bg=self.card_matched_color
            )
            # Alle Kind-Widgets abdunkeln
            for child in card.frame.winfo_children():
                try:
                    child.config(bg=self.card_matched_color)
                except:
                    pass
        if card.text_widget:
            card.text_widget.config(
                bg=self.card_matched_color,
                fg='#5a5a5a'
            )
    
    def _reset_selection(self):
        """Hebt die Auswahl beider Karten auf (kein Paar)"""
        if self.first_card:
            self._deselect_card(self.first_card)
        if self.second_card:
            self._deselect_card(self.second_card)
        self.first_card = None
        self.second_card = None
        self.is_checking = False
    
    def _update_stats(self):
        """Aktualisiert die Statistik-Anzeige"""
        self.pairs_label.config(text=f"Paare: {self.matches_found}/{self.total_pairs}")
        self.attempts_label.config(text=f"Versuche: {self.attempts}")
    
    def update_round(self, round_number: int):
        """Aktualisiert die Runden-Anzeige"""
        self.round_label.config(text=f"Runde: {round_number}")
    
    def _on_game_complete(self):
        """Wird aufgerufen wenn alle Paare gefunden wurden"""
        # Zeige Erfolgs-Nachricht
        self.hint_label.config(
            text=f"🎉 Alle {self.total_pairs} Paare in {self.attempts} Versuchen gefunden!",
            fg=self.accent_success,
            font=("Consolas", 11, "bold")
        )
        
        # Highlight "Neue Runde" Button
        self.new_round_btn.config(
            bg=self.accent_success,
            text="🔄 Nächste Runde!"
        )
        
        if self.on_game_complete:
            self.on_game_complete(self.matches_found, self.attempts)
    
    def _on_new_round(self):
        """Callback für Neue Runde"""
        # Reset Button-Styling
        self.new_round_btn.config(
            bg=self.accent_primary,
            text="🔄 Neue Runde"
        )
        self.hint_label.config(
            text="Finde die passenden Frage-Antwort-Paare!",
            fg=self.text_primary,
            font=("Consolas", 10, "italic")
        )
        
        if self.on_new_round:
            self.on_new_round()
    
    def _on_grid_changed(self):
        """Callback wenn Grid-Größe geändert wird"""
        new_grid = self.grid_var.get()
        if new_grid != self.current_grid:
            self.current_grid = new_grid
            if self.on_grid_changed:
                self.on_grid_changed(new_grid)
    
    def cleanup(self):
        """Räumt Ressourcen auf"""
        self.cards.clear()
        self.first_card = None
        self.second_card = None

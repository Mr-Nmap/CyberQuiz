"""
Flashcard Tab UI Component
Handles the flashcard/learning card interface
"""

import tkinter as tk
from tkinter import ttk


class FlashcardTab:
    """Flashcard Tab UI Component"""
    
    def __init__(self, parent, app):
        """
        Initialize Flashcard Tab
        
        Args:
            parent: Parent notebook widget
            app: Main application instance
        """
        self.app = app
        self.tab = ttk.Frame(parent)
        parent.add(self.tab, text="Lernkarten")
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the Flashcard Tab UI"""
        # Frage-Frame
        question_frame = ttk.LabelFrame(self.tab, text="Frage")
        question_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Frage-Text
        self.app.flashcard_question = tk.Text(
            question_frame, 
            wrap=tk.WORD, 
            height=10, 
            font=(self.app.font_family, self.app.font_size.get())
        )
        self.app.flashcard_question.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.app.flashcard_question.config(state=tk.DISABLED)
        
        # Antwort-Frame
        answer_frame = ttk.LabelFrame(self.tab, text="Richtige Antwort")
        answer_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Antwort-Text
        self.app.flashcard_answer = tk.Text(
            answer_frame, 
            wrap=tk.WORD, 
            height=10, 
            font=(self.app.font_family, self.app.font_size.get())
        )
        self.app.flashcard_answer.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.app.flashcard_answer.config(state=tk.DISABLED)
        
        # Navigation-Frame
        nav_frame = ttk.Frame(self.tab)
        nav_frame.pack(fill=tk.X, pady=10)
        
        # Zurück-Button
        self.app.prev_card_btn = ttk.Button(nav_frame, text="Zurück", command=self.app._prev_flashcard)
        self.app.prev_card_btn.pack(side=tk.LEFT, padx=10)
        
        # Weiter-Button
        self.app.next_card_btn = ttk.Button(nav_frame, text="Weiter", command=self.app._next_flashcard)
        self.app.next_card_btn.pack(side=tk.LEFT, padx=10)
        
        # Zähler
        self.app.flashcard_counter = ttk.Label(nav_frame, text="Karte 0/0")
        self.app.flashcard_counter.pack(side=tk.RIGHT, padx=10)

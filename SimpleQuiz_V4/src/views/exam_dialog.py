"""
Exam Options Dialog - Konfiguration für Prüfungsmodus
Erlaubt das Aufteilen aller Fragen in Exam-Pakete mit Timer und Pass Score
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Optional, Callable, Dict, Any
import random
import math


class ExamOptionsDialog:
    """
    Dialog für Exam-Konfiguration:
    - Number of Questions (Slider)
    - Pass Score (Slider)
    - Time Allowed (Slider)
    - Exam-Auswahl (Dropdown)
    - Allow Viewing Answers (Toggle)
    """
    
    def __init__(self, parent, total_questions: int, theme_mode: str = 'cyber',
                 font_size: int = 10, on_start: Optional[Callable] = None):
        self.parent = parent
        self.total_questions = total_questions
        self.theme_mode = theme_mode
        self.font_size = font_size
        self.on_start = on_start
        
        # Exam-Pakete (werden bei Slider-Änderung generiert)
        self.exam_packages: List[List[int]] = []
        
        # Ergebnis
        self.result: Optional[Dict[str, Any]] = None
        
        self._create_dialog()
    
    def _create_dialog(self):
        """Erstellt den Dialog"""
        from src.ui.modern_theme import ModernTheme
        self.theme = ModernTheme(self.theme_mode)
        colors = self.theme.colors
        
        # Dialog-Fenster
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Exam Options")
        self.dialog.geometry("620x560")
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Dunkle Titelleiste (Windows 10/11)
        self._apply_dark_titlebar()
        
        # Hintergrund
        self.dialog.configure(bg=colors['bg_primary'])
        
        # Hauptframe
        main = tk.Frame(self.dialog, bg=colors['bg_primary'])
        main.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)
        
        # === NUMBER OF QUESTIONS ===
        self._create_questions_slider(main, colors)
        
        # === PASS SCORE ===
        self._create_pass_score_slider(main, colors)
        
        # === TIME ALLOWED ===
        self._create_time_slider(main, colors)
        
        # === SEPARATOR ===
        sep = tk.Frame(main, bg=colors['border'], height=1)
        sep.pack(fill=tk.X, pady=(15, 10))
        
        # === EXAMS SECTION ===
        self._create_exams_section(main, colors)
        
        # === ALLOW VIEWING ANSWERS ===
        self._create_allow_answers_toggle(main, colors)
        
        # === BUTTONS ===
        self._create_buttons(main, colors)
        
        # Initiale Berechnung
        self._update_exam_packages()
        
        # Zentriere Dialog
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() - 620) // 2
        y = self.parent.winfo_y() + (self.parent.winfo_height() - 560) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def _apply_dark_titlebar(self):
        """Aktiviert dunkle Titelleiste für Windows 10/11"""
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.dialog.winfo_id())
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
                ctypes.byref(ctypes.c_int(1)), ctypes.sizeof(ctypes.c_int)
            )
        except:
            pass
    
    def _create_questions_slider(self, parent, colors):
        """Erstellt den Questions-Slider"""
        frame = tk.Frame(parent, bg=colors['bg_primary'])
        frame.pack(fill=tk.X, pady=(0, 15))
        
        # Header
        header = tk.Frame(frame, bg=colors['bg_primary'])
        header.pack(fill=tk.X)
        
        tk.Label(header, text="Number of Questions", font=("Consolas", 11, "bold"),
                 bg=colors['bg_primary'], fg=colors['accent_success']).pack(side=tk.LEFT)
        
        self.questions_label = tk.Label(header, text=f"{self.total_questions}/{self.total_questions}",
                                         font=("Consolas", 11, "bold"),
                                         bg=colors['bg_primary'], fg=colors['text_primary'])
        self.questions_label.pack(side=tk.RIGHT)
        
        # Slider
        self.questions_var = tk.IntVar(value=self.total_questions)
        
        # Minimum: 10 Fragen oder total_questions wenn weniger
        min_q = min(10, self.total_questions)
        
        self.questions_slider = tk.Scale(
            frame, from_=min_q, to=self.total_questions,
            orient=tk.HORIZONTAL, variable=self.questions_var,
            command=self._on_questions_changed,
            bg=colors['bg_primary'], fg=colors['text_primary'],
            troughcolor=colors['bg_tertiary'],
            highlightbackground=colors['bg_primary'],
            activebackground=colors['accent_success'],
            sliderrelief=tk.FLAT,
            showvalue=False, length=560, sliderlength=20
        )
        self.questions_slider.pack(fill=tk.X, pady=(5, 0))
    
    def _create_pass_score_slider(self, parent, colors):
        """Erstellt den Pass Score Slider"""
        frame = tk.Frame(parent, bg=colors['bg_primary'])
        frame.pack(fill=tk.X, pady=(0, 15))
        
        # Header
        header = tk.Frame(frame, bg=colors['bg_primary'])
        header.pack(fill=tk.X)
        
        tk.Label(header, text="Pass Score", font=("Consolas", 11, "bold"),
                 bg=colors['bg_primary'], fg=colors['accent_warning']).pack(side=tk.LEFT)
        
        self.pass_score_label = tk.Label(header, text="750 / 1000",
                                          font=("Consolas", 11, "bold"),
                                          bg=colors['bg_primary'], fg=colors['text_primary'])
        self.pass_score_label.pack(side=tk.RIGHT)
        
        # Slider (100-1000 in 10er Schritten)
        self.pass_score_var = tk.IntVar(value=750)
        
        self.pass_score_slider = tk.Scale(
            frame, from_=100, to=1000,
            orient=tk.HORIZONTAL, variable=self.pass_score_var,
            command=self._on_pass_score_changed,
            resolution=10,
            bg=colors['bg_primary'], fg=colors['text_primary'],
            troughcolor=colors['bg_tertiary'],
            highlightbackground=colors['bg_primary'],
            activebackground=colors['accent_warning'],
            sliderrelief=tk.FLAT,
            showvalue=False, length=560, sliderlength=20
        )
        self.pass_score_slider.pack(fill=tk.X, pady=(5, 0))
    
    def _create_time_slider(self, parent, colors):
        """Erstellt den Time Allowed Slider"""
        frame = tk.Frame(parent, bg=colors['bg_primary'])
        frame.pack(fill=tk.X, pady=(0, 5))
        
        # Header
        header = tk.Frame(frame, bg=colors['bg_primary'])
        header.pack(fill=tk.X)
        
        tk.Label(header, text="Prüfungszeit", font=("Consolas", 11, "bold"),
                 bg=colors['bg_primary'], fg=colors['accent_error']).pack(side=tk.LEFT)
        
        self.time_label = tk.Label(header, text="01:30",
                                    font=("Consolas", 11, "bold"),
                                    bg=colors['bg_primary'], fg=colors['text_primary'])
        self.time_label.pack(side=tk.RIGHT)
        
        # Slider (5 Minuten bis 2 Stunden, in 5-Minuten-Schritten)
        self.time_var = tk.IntVar(value=90)  # 90 Minuten default
        
        self.time_slider = tk.Scale(
            frame, from_=5, to=120,
            orient=tk.HORIZONTAL, variable=self.time_var,
            command=self._on_time_changed,
            resolution=5,
            bg=colors['bg_primary'], fg=colors['text_primary'],
            troughcolor=colors['bg_tertiary'],
            highlightbackground=colors['bg_primary'],
            activebackground=colors['accent_error'],
            sliderrelief=tk.FLAT,
            showvalue=False, length=560, sliderlength=20
        )
        self.time_slider.pack(fill=tk.X, pady=(5, 0))
    
    def _create_exams_section(self, parent, colors):
        """Erstellt die Exams-Auswahl"""
        frame = tk.Frame(parent, bg=colors['bg_primary'])
        frame.pack(fill=tk.X, pady=(5, 10))
        
        # Header
        header = tk.Frame(frame, bg=colors['bg_primary'])
        header.pack(fill=tk.X)
        
        tk.Label(header, text="Exams", font=("Consolas", 11, "bold"),
                 bg=colors['bg_primary'], fg=colors['text_primary']).pack(side=tk.LEFT)
        
        self.exams_count_label = tk.Label(header, text="1 Available",
                                           font=("Consolas", 11, "bold"),
                                           bg=colors['bg_primary'], fg=colors['text_primary'])
        self.exams_count_label.pack(side=tk.RIGHT)
        
        # Dropdown für Exam-Auswahl
        dropdown_frame = tk.Frame(frame, bg=colors['bg_secondary'], relief=tk.SUNKEN, borderwidth=1)
        dropdown_frame.pack(fill=tk.X, pady=(8, 0))
        
        self.exam_var = tk.StringVar(value="Exam 1")
        self.exam_combo = ttk.Combobox(
            dropdown_frame,
            textvariable=self.exam_var,
            state='readonly',
            font=("Consolas", self.font_size),
            width=60
        )
        self.exam_combo.pack(fill=tk.X, padx=2, pady=2)
        self.exam_combo.bind('<<ComboboxSelected>>', self._on_exam_selected)
        
        # Fragen-Anzahl Label für ausgewähltes Exam
        self.exam_questions_label = tk.Label(
            dropdown_frame, text="",
            font=("Consolas", 9),
            bg=colors['bg_secondary'], fg=colors['text_tertiary'],
            anchor=tk.E
        )
        self.exam_questions_label.pack(fill=tk.X, padx=5, pady=(0, 2))
    
    def _create_allow_answers_toggle(self, parent, colors):
        """Erstellt den Allow Viewing Answers Toggle"""
        frame = tk.Frame(parent, bg=colors['bg_primary'])
        frame.pack(fill=tk.X, pady=(10, 10))
        
        # Separator
        sep = tk.Frame(frame, bg=colors['border'], height=1)
        sep.pack(fill=tk.X, pady=(0, 10))
        
        toggle_frame = tk.Frame(frame, bg=colors['bg_primary'])
        toggle_frame.pack(fill=tk.X)
        
        tk.Label(toggle_frame, text="Allow Viewing Answers",
                 font=("Consolas", 11),
                 bg=colors['bg_primary'], fg=colors['text_primary']).pack(side=tk.LEFT)
        
        self.allow_answers_var = tk.BooleanVar(value=True)
        
        # Toggle-Button (simuliert einen Switch)
        self.toggle_btn = tk.Button(
            toggle_frame, text="  ON  ",
            font=("Consolas", 9, "bold"),
            bg=colors['accent_info'], fg='white',
            relief=tk.FLAT, borderwidth=0,
            command=self._toggle_answers,
            cursor='hand2',
            padx=8, pady=2
        )
        self.toggle_btn.pack(side=tk.RIGHT)
    
    def _create_buttons(self, parent, colors):
        """Erstellt Start/Cancel Buttons"""
        frame = tk.Frame(parent, bg=colors['bg_primary'])
        frame.pack(fill=tk.X, pady=(10, 0))
        
        # Cancel
        cancel_btn = tk.Button(
            frame, text="Cancel",
            font=("Consolas", 11),
            bg=colors['bg_tertiary'], fg=colors['text_primary'],
            relief=tk.FLAT, borderwidth=0,
            command=self._on_cancel,
            cursor='hand2',
            padx=25, pady=8
        )
        cancel_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Start
        start_btn = tk.Button(
            frame, text="Start",
            font=("Consolas", 11, "bold"),
            bg=colors['accent_info'], fg='white',
            relief=tk.FLAT, borderwidth=0,
            command=self._on_start,
            cursor='hand2',
            padx=25, pady=8
        )
        start_btn.pack(side=tk.RIGHT)
    
    # === SLIDER CALLBACKS ===
    
    def _on_questions_changed(self, value):
        """Callback wenn Questions-Slider geändert wird"""
        num = int(value)
        self.questions_label.config(text=f"{num}/{self.total_questions}")
        self._update_exam_packages()
    
    def _on_pass_score_changed(self, value):
        """Callback wenn Pass Score Slider geändert wird"""
        score = int(value)
        self.pass_score_label.config(text=f"{score} / 1000")
    
    def _on_time_changed(self, value):
        """Callback wenn Time Slider geändert wird"""
        minutes = int(value)
        hours = minutes // 60
        mins = minutes % 60
        if hours > 0:
            self.time_label.config(text=f"{hours:02d}:{mins:02d}")
        else:
            self.time_label.config(text=f"00:{mins:02d}")
    
    def _on_exam_selected(self, event=None):
        """Callback wenn ein Exam ausgewählt wird"""
        idx = self.exam_combo.current()
        if 0 <= idx < len(self.exam_packages):
            count = len(self.exam_packages[idx])
            self.exam_questions_label.config(text=f"{count} Questions")
    
    def _toggle_answers(self):
        """Toggle Allow Viewing Answers"""
        colors = self.theme.colors
        current = self.allow_answers_var.get()
        self.allow_answers_var.set(not current)
        
        if not current:
            self.toggle_btn.config(text="  ON  ", bg=colors['accent_info'])
        else:
            self.toggle_btn.config(text="  OFF ", bg=colors['bg_tertiary'])
    
    # === EXAM PACKAGE GENERATION ===
    
    def _update_exam_packages(self):
        """Generiert Exam-Pakete basierend auf der Fragen-Anzahl"""
        questions_per_exam = self.questions_var.get()
        
        if questions_per_exam <= 0:
            return
        
        # Berechne Anzahl der Exams
        num_exams = math.ceil(self.total_questions / questions_per_exam)
        
        # Generiere Pakete (Indizes 0 bis total_questions-1)
        all_indices = list(range(self.total_questions))
        random.shuffle(all_indices)
        
        self.exam_packages = []
        for i in range(num_exams):
            start = i * questions_per_exam
            end = min(start + questions_per_exam, self.total_questions)
            self.exam_packages.append(all_indices[start:end])
        
        # Update UI
        self.exams_count_label.config(text=f"{num_exams} Available")
        
        # Update Dropdown
        exam_values = []
        for i, pkg in enumerate(self.exam_packages):
            exam_values.append(f"Exam {i + 1}    —    {len(pkg)} Questions")
        
        self.exam_combo['values'] = exam_values
        if exam_values:
            self.exam_combo.current(0)
            self._on_exam_selected()
    
    # === BUTTON CALLBACKS ===
    
    def _on_start(self):
        """Start-Button geklickt"""
        idx = self.exam_combo.current()
        if idx < 0 or idx >= len(self.exam_packages):
            idx = 0
        
        self.result = {
            'questions_per_exam': self.questions_var.get(),
            'pass_score': self.pass_score_var.get(),
            'time_minutes': self.time_var.get(),
            'selected_exam_index': idx,
            'selected_exam_indices': self.exam_packages[idx],
            'allow_viewing_answers': self.allow_answers_var.get(),
            'total_exams': len(self.exam_packages),
            'exam_packages': self.exam_packages
        }
        
        if self.on_start:
            self.on_start(self.result)
        
        self.dialog.destroy()
    
    def _on_cancel(self):
        """Cancel-Button geklickt"""
        self.result = None
        self.dialog.destroy()

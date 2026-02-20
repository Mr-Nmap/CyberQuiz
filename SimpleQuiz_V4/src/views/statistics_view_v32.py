"""
Statistics View V3.2 - Portiert von Version 3.2
Zeigt umfangreiche Statistiken wie in Version 3.2
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, Any, Optional, List
from src.events.event_bus import EventBus

class StatisticsViewV32:
    """
    View für Statistik-Anzeige (Version 3.2 Features)
    Zeigt Lern-Statistiken, Performance-Daten, Filter und Aktionen
    """
    
    def __init__(self, parent: tk.Widget, event_bus: Optional[EventBus] = None, statistics_controller=None, questions=None):
        self.parent = parent
        self.event_bus = event_bus
        self.statistics_controller = statistics_controller
        self.questions = questions or []
        
        # Callbacks
        self.on_filter_applied = None
        self.on_jump_to_question = None
        self.on_session_reset = None
        self.on_all_reset = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Erstellt die UI-Komponenten wie in Version 3.2"""
        # Lade Theme für Farben
        from src.ui.modern_theme import ModernTheme
        self.theme = ModernTheme('cyber')  # Default Theme
        theme = self.theme
        
        # Scrollbarer Hauptframe
        canvas = tk.Canvas(self.parent, highlightthickness=0, bg=theme.colors['bg_primary'])
        scrollbar = ttk.Scrollbar(self.parent, orient="vertical", command=canvas.yview)
        self.main_frame = ttk.Frame(canvas)
        
        # Speichere Canvas und Scrollbar-Referenz
        self.canvas = canvas
        self.scrollbar = scrollbar
        
        # Window erstellen und an Canvas-Breite anpassen
        self.canvas_window = canvas.create_window((0, 0), window=self.main_frame, anchor="nw")
        
        # Bei Canvas-Resize: Passe Window-Breite und Scrollbar-Sichtbarkeit an
        def on_canvas_configure(event):
            canvas.itemconfig(self.canvas_window, width=event.width)
            # Update scrollregion
            canvas.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Verstecke Scrollbar wenn nicht nötig
            self._update_scrollbar_visibility()
        
        # Bei Frame-Resize: Update scrollregion und Scrollbar
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            self._update_scrollbar_visibility()
        
        canvas.bind("<Configure>", on_canvas_configure)
        self.main_frame.bind("<Configure>", on_frame_configure)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # === AKTUELLE SITZUNG ===
        self._create_session_section()
        
        # === GESAMTSTATISTIKEN ===
        self._create_overall_section()
        
        # === EXAM-HISTORIE ===
        self._create_exam_history_section()
        
        # === SCHWACHE FRAGEN ===
        self._create_weak_questions_section()
        
        # === ANTWORTVERTEILUNG ===
        self._create_distribution_section()
        
        # === FILTER & NAVIGATION ===
        self._create_filter_section()
        
        # === AKTIONEN ===
        self._create_actions_section()
    
    def _create_session_section(self):
        """Erstellt den Session-Statistik-Bereich"""
        session_frame = ttk.LabelFrame(self.main_frame, text="📊 Aktuelle Sitzung", padding=15)
        session_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        grid = ttk.Frame(session_frame)
        grid.pack(fill=tk.X)
        
        # Richtig
        ttk.Label(grid, text="Richtig:", font=("Consolas", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.session_correct_var = tk.StringVar(value="0")
        ttk.Label(grid, textvariable=self.session_correct_var, foreground="green").grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Falsch
        ttk.Label(grid, text="Falsch:", font=("Consolas", 10, "bold")).grid(row=0, column=2, sticky=tk.W, padx=15, pady=2)
        self.session_incorrect_var = tk.StringVar(value="0")
        ttk.Label(grid, textvariable=self.session_incorrect_var, foreground="red").grid(row=0, column=3, sticky=tk.W, padx=5, pady=2)
        
        # Genauigkeit
        ttk.Label(grid, text="Genauigkeit:", font=("Consolas", 10, "bold")).grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.session_accuracy_var = tk.StringVar(value="0.0%")
        ttk.Label(grid, textvariable=self.session_accuracy_var, foreground=self.theme.colors['text_primary']).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Zeit
        ttk.Label(grid, text="Zeit:", font=("Consolas", 10, "bold")).grid(row=1, column=2, sticky=tk.W, padx=15, pady=2)
        self.session_time_var = tk.StringVar(value="0s")
        ttk.Label(grid, textvariable=self.session_time_var).grid(row=1, column=3, sticky=tk.W, padx=5, pady=2)
    
    def _create_overall_section(self):
        """Erstellt den Gesamtstatistik-Bereich"""
        overall_frame = ttk.LabelFrame(self.main_frame, text="📈 Gesamtstatistiken", padding=15)
        overall_frame.pack(fill=tk.X, padx=10, pady=5)
        
        grid = ttk.Frame(overall_frame)
        grid.pack(fill=tk.X)
        
        # Sitzungen
        ttk.Label(grid, text="Sitzungen:", font=("Consolas", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.total_sessions_var = tk.StringVar(value="0")
        ttk.Label(grid, textvariable=self.total_sessions_var).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Gesamtzeit
        ttk.Label(grid, text="Gesamtzeit:", font=("Consolas", 10, "bold")).grid(row=0, column=2, sticky=tk.W, padx=15, pady=2)
        self.total_time_var = tk.StringVar(value="0s")
        ttk.Label(grid, textvariable=self.total_time_var).grid(row=0, column=3, sticky=tk.W, padx=5, pady=2)
        
        # Richtig (gesamt) - kumulativ aus question_stats
        ttk.Label(grid, text="Richtig (gesamt):", font=("Consolas", 10, "bold")).grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.overall_correct_var = tk.StringVar(value="0")
        ttk.Label(grid, textvariable=self.overall_correct_var, foreground="green").grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Falsch (gesamt) - kumulativ aus question_stats
        ttk.Label(grid, text="Falsch (gesamt):", font=("Consolas", 10, "bold")).grid(row=1, column=2, sticky=tk.W, padx=15, pady=2)
        self.overall_incorrect_var = tk.StringVar(value="0")
        ttk.Label(grid, textvariable=self.overall_incorrect_var, foreground="red").grid(row=1, column=3, sticky=tk.W, padx=5, pady=2)
        
        # Summe (Richtig + Falsch)
        ttk.Label(grid, text="Antworten gesamt:", font=("Consolas", 10, "bold")).grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.overall_total_answers_var = tk.StringVar(value="0")
        ttk.Label(grid, textvariable=self.overall_total_answers_var).grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Gesamtgenauigkeit
        ttk.Label(grid, text="Gesamtgenauigkeit:", font=("Consolas", 10, "bold")).grid(row=2, column=2, sticky=tk.W, padx=15, pady=2)
        self.overall_accuracy_var = tk.StringVar(value="0.0%")
        ttk.Label(grid, textvariable=self.overall_accuracy_var, foreground=self.theme.colors['text_primary']).grid(row=2, column=3, sticky=tk.W, padx=5, pady=2)
        
        # Einzigartige Fragen beantwortet
        ttk.Label(grid, text="Einzigartige Fragen:", font=("Consolas", 10, "bold")).grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
        self.unique_answered_var = tk.StringVar(value="0 / 0")
        ttk.Label(grid, textvariable=self.unique_answered_var, foreground="#00D9FF").grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Unbeantwortet
        ttk.Label(grid, text="Unbeantwortet:", font=("Consolas", 10, "bold")).grid(row=3, column=2, sticky=tk.W, padx=15, pady=2)
        self.unanswered_total_var = tk.StringVar(value="0")
        ttk.Label(grid, textvariable=self.unanswered_total_var, foreground="#FFA500").grid(row=3, column=3, sticky=tk.W, padx=5, pady=2)
    
    def _create_exam_history_section(self):
        """Erstellt den Exam-Historie-Bereich"""
        exam_frame = ttk.LabelFrame(self.main_frame, text="📝 Exam-Historie", padding=15)
        exam_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Zusammenfassung
        summary_grid = ttk.Frame(exam_frame)
        summary_grid.pack(fill=tk.X, pady=(0, 8))
        
        ttk.Label(summary_grid, text="Exams absolviert:", font=("Consolas", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.exam_total_var = tk.StringVar(value="0")
        ttk.Label(summary_grid, textvariable=self.exam_total_var).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(summary_grid, text="Bestanden:", font=("Consolas", 10, "bold")).grid(row=0, column=2, sticky=tk.W, padx=15, pady=2)
        self.exam_passed_var = tk.StringVar(value="0")
        ttk.Label(summary_grid, textvariable=self.exam_passed_var, foreground="green").grid(row=0, column=3, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(summary_grid, text="Durchgefallen:", font=("Consolas", 10, "bold")).grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.exam_failed_var = tk.StringVar(value="0")
        ttk.Label(summary_grid, textvariable=self.exam_failed_var, foreground="red").grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(summary_grid, text="Bestehensquote:", font=("Consolas", 10, "bold")).grid(row=1, column=2, sticky=tk.W, padx=15, pady=2)
        self.exam_pass_rate_var = tk.StringVar(value="0.0%")
        ttk.Label(summary_grid, textvariable=self.exam_pass_rate_var, foreground="#00D9FF").grid(row=1, column=3, sticky=tk.W, padx=5, pady=2)
        
        # Letzte Exams Tabelle
        ttk.Label(exam_frame, text="Letzte Ergebnisse:", font=("Consolas", 10, "bold")).pack(anchor=tk.W, pady=(5, 3))
        
        list_frame = ttk.Frame(exam_frame)
        list_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.exam_history_listbox = tk.Listbox(list_frame, height=6, font=("Consolas", 9))
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.exam_history_listbox.yview)
        self.exam_history_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.exam_history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def _create_weak_questions_section(self):
        """Erstellt den Schwache-Fragen-Bereich"""
        weak_frame = ttk.LabelFrame(self.main_frame, text="⚠️ Schwache Fragen (≤50% Genauigkeit)", padding=15)
        weak_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Listbox für schwache Fragen
        list_frame = ttk.Frame(weak_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        self.weak_questions_listbox = tk.Listbox(list_frame, height=10, font=("Consolas", 9))
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.weak_questions_listbox.yview)
        self.weak_questions_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.weak_questions_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        buttons_frame = ttk.Frame(weak_frame)
        buttons_frame.pack(fill=tk.X)
        
        ttk.Button(buttons_frame, text="Zu schwacher Frage springen", 
                  command=self._jump_to_weak_question).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Nur schwache Fragen üben", 
                  command=self._practice_weak_questions).pack(side=tk.LEFT, padx=5)
    
    def _create_distribution_section(self):
        """Erstellt den Antwortverteilungs-Bereich"""
        dist_frame = ttk.LabelFrame(self.main_frame, text="📊 Verteilung der richtigen Antworten", padding=15)
        dist_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Info-Text
        info_label = ttk.Label(dist_frame, 
                              text="Zeigt, wie oft A, B, C, D, E, F, G, H als richtige Antwort vorkommt:",
                              font=("Consolas", 9))
        info_label.pack(anchor=tk.W, pady=(0, 5))
        
        # Verteilungs-Grid
        self.distribution_frame = ttk.Frame(dist_frame)
        self.distribution_frame.pack(fill=tk.X, pady=5)
        
        # Erstelle Labels für A-H
        self.distribution_labels = {}
        for i, letter in enumerate(['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']):
            frame = ttk.Frame(self.distribution_frame)
            frame.grid(row=i//4, column=i%4, padx=10, pady=5, sticky=tk.W)
            
            ttk.Label(frame, text=f"{letter}:", font=("Consolas", 10, "bold")).pack(side=tk.LEFT)
            label = ttk.Label(frame, text="0", foreground="#00D9FF", font=("Consolas", 10))
            label.pack(side=tk.LEFT, padx=5)
            self.distribution_labels[letter] = label
        
        # Analyse-Text
        self.distribution_analysis_var = tk.StringVar(value="Keine Daten verfügbar")
        analysis_label = ttk.Label(dist_frame, textvariable=self.distribution_analysis_var, 
                                  foreground="#00ff00", wraplength=600, font=("Consolas", 9))
        analysis_label.pack(anchor=tk.W, pady=(5, 0))
        
        # Update-Button
        ttk.Button(dist_frame, text="🔄 Verteilung aktualisieren", 
                  command=self._update_answer_distribution).pack(anchor=tk.W, pady=(5, 0))
    
    def _create_filter_section(self):
        """Erstellt den Filter-Bereich"""
        filter_frame = ttk.LabelFrame(self.main_frame, text="🔍 Filter & Navigation", padding=15)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.filter_var = tk.StringVar(value="all")
        
        # Erste Reihe
        row1 = ttk.Frame(filter_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Radiobutton(row1, text="Alle Fragen", variable=self.filter_var, 
                       value="all", command=self._apply_filter).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(row1, text="Noch nicht beantwortet", variable=self.filter_var, 
                       value="unanswered", command=self._apply_filter).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(row1, text="Selten beantwortet (≤1x)", variable=self.filter_var, 
                       value="rarely_answered", command=self._apply_filter).pack(side=tk.LEFT, padx=5)
        
        # Zweite Reihe
        row2 = ttk.Frame(filter_frame)
        row2.pack(fill=tk.X, pady=2)
        
        ttk.Radiobutton(row2, text="Schwache Fragen", variable=self.filter_var, 
                       value="weak", command=self._apply_filter).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(row2, text="Richtig beantwortet", variable=self.filter_var, 
                       value="correct", command=self._apply_filter).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(row2, text="Falsch beantwortet", variable=self.filter_var, 
                       value="incorrect", command=self._apply_filter).pack(side=tk.LEFT, padx=5)
    
    def _create_actions_section(self):
        """Erstellt den Aktions-Bereich"""
        actions_frame = ttk.LabelFrame(self.main_frame, text="🔧 Aktionen", padding=15)
        actions_frame.pack(fill=tk.X, padx=10, pady=(5, 10))
        
        # Erste Reihe
        row1 = ttk.Frame(actions_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Button(row1, text="📊 Statistiken aktualisieren", 
                  command=self._update_all_statistics).pack(side=tk.LEFT, padx=5)
        ttk.Button(row1, text="🔄 Session zurücksetzen", 
                  command=self._reset_session).pack(side=tk.LEFT, padx=5)
        ttk.Button(row1, text="⚠️ Alle Statistiken löschen", 
                  command=self._reset_all).pack(side=tk.LEFT, padx=5)
        
        # Zweite Reihe
        row2 = ttk.Frame(actions_frame)
        row2.pack(fill=tk.X, pady=2)
        
        ttk.Button(row2, text="📋 Detailbericht anzeigen", 
                  command=self._show_detailed_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(row2, text="💾 Statistiken exportieren", 
                  command=self._export_statistics).pack(side=tk.LEFT, padx=5)
    
    # === PUBLIC METHODEN ===
    
    def update_view(self, data: dict = None):
        """Aktualisiert die View mit neuen Daten (Kompatibilität mit app_mvc.py)"""
        self._update_all_statistics()
    
    # === CALLBACK-METHODEN ===
    
    def _apply_filter(self):
        """Wendet den ausgewählten Filter an"""
        if self.on_filter_applied:
            filter_type = self.filter_var.get()
            self.on_filter_applied(filter_type)
    
    def _jump_to_weak_question(self):
        """Springt zur ausgewählten schwachen Frage"""
        selection = self.weak_questions_listbox.curselection()
        if not selection:
            messagebox.showwarning("Keine Auswahl", "Bitte wählen Sie eine Frage aus der Liste aus.")
            return
        
        # Hole die Fragen-ID aus dem ausgewählten Text
        selected_text = self.weak_questions_listbox.get(selection[0])
        # Extrahiere Fragennummer (z.B. "Q250: ..." -> 250)
        try:
            question_num = int(selected_text.split(":")[0].replace("Q", ""))
            if self.on_jump_to_question:
                self.on_jump_to_question(question_num)
        except:
            messagebox.showerror("Fehler", "Konnte Fragennummer nicht extrahieren.")
    
    def _practice_weak_questions(self):
        """Filtert nur schwache Fragen"""
        self.filter_var.set("weak")
        self._apply_filter()
    
    def _update_all_statistics(self):
        """Aktualisiert alle Statistiken"""
        if self.statistics_controller:
            # Session-Statistiken
            session_stats = self.statistics_controller.get_session_stats()
            self.session_correct_var.set(str(session_stats.get('correct', 0)))
            self.session_incorrect_var.set(str(session_stats.get('incorrect', 0)))
            self.session_accuracy_var.set(f"{session_stats.get('accuracy', 0):.1f}%")
            self.session_time_var.set(session_stats.get('duration_formatted', '0s'))
            
            # Gesamtstatistiken
            overall_stats = self.statistics_controller.get_overall_stats()
            self.total_sessions_var.set(str(overall_stats.get('total_sessions', 0)))
            self.total_time_var.set(overall_stats.get('total_time_formatted', '0s'))
            
            # Kumulative Daten aus question_stats verwenden
            qs_correct = overall_stats.get('qs_correct', 0)
            qs_incorrect = overall_stats.get('qs_incorrect', 0)
            qs_total = overall_stats.get('qs_total', 0)
            qs_accuracy = overall_stats.get('qs_accuracy', 0)
            unique_answered = overall_stats.get('unique_answered', 0)
            total_questions = len(self.questions) if self.questions else 0
            unanswered = total_questions - unique_answered
            
            self.overall_correct_var.set(str(qs_correct))
            self.overall_incorrect_var.set(str(qs_incorrect))
            self.overall_total_answers_var.set(str(qs_total))
            self.overall_accuracy_var.set(f"{qs_accuracy:.1f}%")
            self.unique_answered_var.set(f"{unique_answered} / {total_questions}")
            self.unanswered_total_var.set(str(unanswered))
            
            # Exam-Historie
            self._update_exam_history()
            
            # Schwache Fragen
            self._update_weak_questions_list()
            
            # Antwortverteilung
            self._update_answer_distribution()
    
    def _update_exam_history(self):
        """Lädt und zeigt die Exam-Historie an"""
        import os, json
        
        # Lade exam_history.json
        # Finde data-Pfad relativ zum Modul
        try:
            import sys
            if getattr(sys, 'frozen', False):
                base = os.path.dirname(sys.executable)
            else:
                base = os.path.dirname(os.path.abspath(__file__))
                base = os.path.join(base, '..', '..')
            
            exam_path = os.path.join(base, 'data', 'exam_history.json')
            exam_path = os.path.normpath(exam_path)
        except:
            exam_path = ''
        
        history = []
        if os.path.exists(exam_path):
            try:
                with open(exam_path, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except:
                history = []
        
        # Zusammenfassung berechnen
        total_exams = len(history)
        passed = sum(1 for h in history if h.get('passed', False))
        failed = total_exams - passed
        pass_rate = (passed / total_exams * 100) if total_exams > 0 else 0
        
        self.exam_total_var.set(str(total_exams))
        self.exam_passed_var.set(str(passed))
        self.exam_failed_var.set(str(failed))
        self.exam_pass_rate_var.set(f"{pass_rate:.1f}%")
        
        # Listbox aktualisieren (neueste zuerst)
        self.exam_history_listbox.delete(0, tk.END)
        
        for entry in reversed(history[-20:]):
            timestamp = entry.get('timestamp', '')
            # Formatiere Datum
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(timestamp)
                date_str = dt.strftime('%d.%m.%Y %H:%M')
            except:
                date_str = timestamp[:16] if len(timestamp) >= 16 else timestamp
            
            result = "✅ BESTANDEN" if entry.get('passed') else "❌ DURCHGEFALLEN"
            score = entry.get('score', 0)
            pass_s = entry.get('pass_score', 750)
            correct = entry.get('questions_correct', 0)
            total = entry.get('questions_total', 0)
            accuracy = entry.get('accuracy', 0)
            time_exp = " ⏰" if entry.get('time_expired') else ""
            
            line = f"{date_str}  {result}  Score: {score}/{pass_s}  ({correct}/{total} = {accuracy}%){time_exp}"
            self.exam_history_listbox.insert(tk.END, line)
            
            # Farbe setzen
            idx = self.exam_history_listbox.size() - 1
            if entry.get('passed'):
                self.exam_history_listbox.itemconfig(idx, fg='green')
            else:
                self.exam_history_listbox.itemconfig(idx, fg='red')
    
    def _update_weak_questions_list(self):
        """Aktualisiert die Liste der schwachen Fragen"""
        self.weak_questions_listbox.delete(0, tk.END)
        
        if self.statistics_controller and self.questions:
            # get_weak_questions gibt nur IDs zurück
            weak_question_ids = self.statistics_controller.get_weak_questions(max_accuracy=50.0, min_attempts=1)
            
            # Hole die tatsächlichen Fragen-Objekte
            for q_id in weak_question_ids[:20]:  # Top 20
                # Finde die Frage in self.questions
                question = None
                for q in self.questions:
                    if str(q.id) == str(q_id):
                        question = q
                        break
                
                if question:
                    # Hole Performance-Daten
                    performance = self.statistics_controller.get_question_performance([str(q_id)])
                    if performance:
                        perf = performance[0]
                        question_num = question.question_number
                        question_text = question.question_text[:50]
                        accuracy = perf['accuracy']
                        attempts = perf['total_attempts']
                        
                        display_text = f"Q{question_num}: {question_text}... ({accuracy:.0f}% - {attempts} Versuche)"
                        self.weak_questions_listbox.insert(tk.END, display_text)
            
            if not weak_question_ids:
                self.weak_questions_listbox.insert(tk.END, "✓ Keine schwachen Fragen gefunden!")
    
    def _update_answer_distribution(self):
        """Aktualisiert die Verteilung der richtigen Antworten"""
        if self.statistics_controller:
            distribution = self.statistics_controller.get_answer_distribution(self.questions)
            
            for letter in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']:
                count = distribution.get(letter, 0)
                if letter in self.distribution_labels:
                    self.distribution_labels[letter].config(text=str(count))
            
            # Analyse-Text
            if distribution:
                total = sum(distribution.values())
                if total > 0:
                    most_common = max(distribution, key=distribution.get)
                    least_common = min(distribution, key=distribution.get)
                    analysis = f"Häufigste Antwort: {most_common} ({distribution[most_common]}x), Seltenste: {least_common} ({distribution[least_common]}x)"
                    self.distribution_analysis_var.set(analysis)
                else:
                    self.distribution_analysis_var.set("Keine Daten verfügbar")
            else:
                self.distribution_analysis_var.set("Keine Daten verfügbar")
    
    def _reset_session(self):
        """Setzt die Session-Statistiken zurück"""
        result = messagebox.askyesno("Session zurücksetzen", 
                                   "Möchten Sie die Statistiken der aktuellen Sitzung zurücksetzen?")
        if result and self.statistics_controller:
            self.statistics_controller.reset_session()
            self._update_all_statistics()
            if self.on_session_reset:
                self.on_session_reset()
            messagebox.showinfo("Zurückgesetzt", "Session-Statistiken wurden zurückgesetzt.")
    
    def _reset_all(self):
        """Setzt alle Statistiken zurück"""
        result = messagebox.askyesno("Alle Statistiken löschen", 
                                   "WARNUNG: Möchten Sie wirklich ALLE Statistiken permanent löschen?\n"
                                   "Diese Aktion kann nicht rückgängig gemacht werden!")
        if result:
            confirm = messagebox.askyesno("Bestätigung", 
                                        "Sind Sie sich absolut sicher? Alle Lernfortschritte gehen verloren!")
            if confirm and self.statistics_controller:
                self.statistics_controller.reset_all()
                self._update_all_statistics()
                if self.on_all_reset:
                    self.on_all_reset()
                messagebox.showinfo("Gelöscht", "Alle Statistiken wurden gelöscht.")
    
    def _show_detailed_report(self):
        """Zeigt einen detaillierten Statistikbericht"""
        if not self.statistics_controller:
            return
        
        # Neues Fenster
        report_window = tk.Toplevel(self.parent)
        report_window.title("📊 Detaillierter Statistikbericht")
        report_window.geometry("800x600")
        
        # Scrollbarer Text
        text_frame = ttk.Frame(report_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=("Courier", 10))
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bericht generieren
        report = self._generate_detailed_report()
        text_widget.insert("1.0", report)
        text_widget.config(state=tk.DISABLED)
        
        # Schließen-Button
        ttk.Button(report_window, text="Schließen", command=report_window.destroy).pack(pady=5)
    
    def _generate_detailed_report(self):
        """Generiert einen detaillierten Textbericht"""
        if not self.statistics_controller:
            return "Keine Statistiken verfügbar"
        
        session_stats = self.statistics_controller.get_session_stats()
        overall_stats = self.statistics_controller.get_overall_stats()
        
        report = "=" * 60 + "\n"
        report += "           DETAILLIERTER STATISTIKBERICHT\n"
        report += "=" * 60 + "\n\n"
        
        # Session-Statistiken
        report += "📊 AKTUELLE SITZUNG:\n"
        report += "-" * 30 + "\n"
        report += f"Richtige Antworten:     {session_stats.get('correct', 0)}\n"
        report += f"Falsche Antworten:      {session_stats.get('incorrect', 0)}\n"
        report += f"Gesamt beantwortet:     {session_stats.get('total_answered', 0)}\n"
        report += f"Genauigkeit:            {session_stats.get('accuracy', 0):.1f}%\n"
        report += f"Sitzungsdauer:          {session_stats.get('duration_formatted', '0s')}\n\n"
        
        # Gesamtstatistiken
        qs_correct = overall_stats.get('qs_correct', 0)
        qs_incorrect = overall_stats.get('qs_incorrect', 0)
        qs_total = overall_stats.get('qs_total', 0)
        qs_accuracy = overall_stats.get('qs_accuracy', 0)
        unique_answered = overall_stats.get('unique_answered', 0)
        total_questions = len(self.questions) if self.questions else 0
        unanswered = total_questions - unique_answered
        
        report += "📈 GESAMTSTATISTIKEN:\n"
        report += "-" * 30 + "\n"
        report += f"Gesamte Sitzungen:      {overall_stats.get('total_sessions', 0)}\n"
        report += f"Gesamtzeit:             {overall_stats.get('total_time_formatted', '0s')}\n"
        report += f"Richtig beantwortet:    {qs_correct}\n"
        report += f"Falsch beantwortet:     {qs_incorrect}\n"
        report += f"Antworten gesamt:       {qs_total}\n"
        report += f"Gesamtgenauigkeit:      {qs_accuracy:.1f}%\n"
        report += f"Einzigartige Fragen:    {unique_answered} / {total_questions}\n"
        report += f"Unbeantwortet:          {unanswered}\n\n"
        
        # Schwache Fragen
        weak_question_ids = self.statistics_controller.get_weak_questions(max_accuracy=70.0, min_attempts=1)
        if weak_question_ids and self.questions:
            report += "⚠️ SCHWACHE FRAGEN (≤70% Genauigkeit):\n"
            report += "-" * 50 + "\n"
            
            # Hole Performance-Daten für schwache Fragen
            performance_data = self.statistics_controller.get_question_performance(weak_question_ids[:10])
            
            # Erstelle Mapping: question_id -> question
            question_map = {str(q.id): q for q in self.questions}
            
            for perf in performance_data:
                q_id = perf['question_id']
                question = question_map.get(q_id)
                
                if question:
                    question_num = question.question_number
                    question_text = question.question_text[:50]
                    accuracy = perf['accuracy']
                    correct = perf['correct']
                    total = perf['total_attempts']
                    
                    report += f"Q{question_num:3}: {question_text}...\n"
                    report += f"     Genauigkeit: {accuracy:.1f}% ({correct}/{total})\n\n"
        
        return report
    
    def _update_scrollbar_visibility(self):
        """Versteckt Scrollbar wenn Inhalt kleiner als Canvas ist"""
        try:
            # Hole Canvas-Höhe und Scrollregion-Höhe
            canvas_height = self.canvas.winfo_height()
            bbox = self.canvas.bbox("all")
            
            if bbox:
                content_height = bbox[3] - bbox[1]
                
                # Zeige Scrollbar nur wenn Inhalt größer als Canvas
                if content_height > canvas_height:
                    self.scrollbar.pack(side="right", fill="y")
                else:
                    self.scrollbar.pack_forget()
        except:
            pass
    
    def _export_statistics(self):
        """Exportiert Statistiken in eine Datei"""
        file_path = filedialog.asksaveasfilename(
            title="Statistiken exportieren",
            defaultextension=".txt",
            filetypes=[("Text-Dateien", "*.txt"), ("Alle Dateien", "*.*")]
        )
        
        if file_path:
            try:
                report = self._generate_detailed_report()
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(report)
                messagebox.showinfo("Export erfolgreich", f"Statistiken wurden exportiert nach:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Export-Fehler", f"Fehler beim Exportieren:\n{str(e)}")
    
    def cleanup(self):
        """Räumt Ressourcen auf"""
        pass

"""
Timer Dialog - Ermöglicht zeitbasiertes Training mit Bericht
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time


class TimerDialog(tk.Toplevel):
    """Dialog für Timer-Einstellung und Bericht"""
    
    def __init__(self, parent, on_timer_complete=None):
        super().__init__(parent)
        
        self.title("⏱️ Timer einstellen")
        self.geometry("400x250")
        self.transient(parent)
        self.grab_set()
        
        self.on_timer_complete = on_timer_complete
        self.timer_id = None
        self.start_time = None
        self.target_seconds = 0
        
        self._setup_ui()
        
        # Zentriere Dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def _setup_ui(self):
        """Erstellt die UI"""
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Titel
        title_label = ttk.Label(main_frame, text="Timer für Training einstellen", 
                               font=("Consolas", 12, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Zeit-Eingabe
        time_frame = ttk.LabelFrame(main_frame, text="Trainingszeit", padding=10)
        time_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Minuten
        minutes_frame = ttk.Frame(time_frame)
        minutes_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(minutes_frame, text="Minuten:", font=("Consolas", 10)).pack(side=tk.LEFT)
        self.minutes_var = tk.IntVar(value=15)
        minutes_spinbox = ttk.Spinbox(minutes_frame, from_=1, to=180, 
                                      textvariable=self.minutes_var, width=10)
        minutes_spinbox.pack(side=tk.LEFT, padx=10)
        
        # Vorschläge
        suggestions_frame = ttk.Frame(time_frame)
        suggestions_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(suggestions_frame, text="Schnellauswahl:", font=("Consolas", 9)).pack(side=tk.LEFT)
        
        for minutes in [5, 10, 15, 30, 60]:
            btn = ttk.Button(suggestions_frame, text=f"{minutes}m", 
                           command=lambda m=minutes: self.minutes_var.set(m),
                           width=5)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Info
        info_label = ttk.Label(main_frame, 
                              text="Nach Ablauf der Zeit wird ein Bericht mit deinen\nErgebnissen angezeigt.",
                              font=("Consolas", 9), foreground="#00D9FF")
        info_label.pack(pady=(0, 20))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Timer starten", 
                  command=self._start_timer).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Abbrechen", 
                  command=self.destroy).pack(side=tk.LEFT, padx=5)
    
    def _start_timer(self):
        """Startet den Timer"""
        minutes = self.minutes_var.get()
        if minutes <= 0:
            messagebox.showwarning("Ungültig", "Bitte gib eine gültige Zeit ein.")
            return
        
        self.target_seconds = minutes * 60
        self.start_time = time.time()
        
        # Schließe Dialog
        self.destroy()
        
        # Starte Timer im Hauptfenster
        if self.on_timer_complete:
            self._schedule_timer_check()
    
    def _schedule_timer_check(self):
        """Plant die nächste Timer-Überprüfung"""
        if not self.start_time:
            return
        
        elapsed = time.time() - self.start_time
        
        if elapsed >= self.target_seconds:
            # Timer abgelaufen
            if self.on_timer_complete:
                self.on_timer_complete()
        else:
            # Prüfe in 1 Sekunde erneut
            self.timer_id = self.master.after(1000, self._schedule_timer_check)


class TimerReportDialog(tk.Toplevel):
    """Dialog für Timer-Bericht"""
    
    def __init__(self, parent, stats):
        super().__init__(parent)
        
        self.title("⏱️ Timer abgelaufen - Bericht")
        self.geometry("500x400")
        self.transient(parent)
        self.grab_set()
        
        self.stats = stats
        
        self._setup_ui()
        
        # Zentriere Dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def _setup_ui(self):
        """Erstellt die UI"""
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Titel
        title_label = ttk.Label(main_frame, text="⏱️ Timer abgelaufen!", 
                               font=("Consolas", 14, "bold"), foreground="#FF6B6B")
        title_label.pack(pady=(0, 20))
        
        # Statistiken
        stats_frame = ttk.LabelFrame(main_frame, text="Deine Ergebnisse", padding=15)
        stats_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Grid für Statistiken
        grid = ttk.Frame(stats_frame)
        grid.pack(fill=tk.BOTH, expand=True)
        
        # Fragen beantwortet
        ttk.Label(grid, text="Fragen beantwortet:", font=("Consolas", 11, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=5)
        ttk.Label(grid, text=str(self.stats.get('total_answered', 0)), 
                 font=("Consolas", 11), foreground="#00D9FF").grid(
            row=0, column=1, sticky=tk.W, padx=20, pady=5)
        
        # Richtig
        ttk.Label(grid, text="Richtig:", font=("Consolas", 11, "bold")).grid(
            row=1, column=0, sticky=tk.W, pady=5)
        ttk.Label(grid, text=str(self.stats.get('correct', 0)), 
                 font=("Consolas", 11), foreground="#00FF41").grid(
            row=1, column=1, sticky=tk.W, padx=20, pady=5)
        
        # Falsch
        ttk.Label(grid, text="Falsch:", font=("Consolas", 11, "bold")).grid(
            row=2, column=0, sticky=tk.W, pady=5)
        ttk.Label(grid, text=str(self.stats.get('incorrect', 0)), 
                 font=("Consolas", 11), foreground="#FF0000").grid(
            row=2, column=1, sticky=tk.W, padx=20, pady=5)
        
        # Genauigkeit
        ttk.Label(grid, text="Genauigkeit:", font=("Consolas", 11, "bold")).grid(
            row=3, column=0, sticky=tk.W, pady=5)
        accuracy = self.stats.get('accuracy', 0)
        accuracy_color = "#00FF41" if accuracy >= 80 else "#FFA500" if accuracy >= 60 else "#FF0000"
        ttk.Label(grid, text=f"{accuracy:.1f}%", 
                 font=("Consolas", 11, "bold"), foreground=accuracy_color).grid(
            row=3, column=1, sticky=tk.W, padx=20, pady=5)
        
        # Zeit
        ttk.Label(grid, text="Trainingszeit:", font=("Consolas", 11, "bold")).grid(
            row=4, column=0, sticky=tk.W, pady=5)
        ttk.Label(grid, text=self.stats.get('duration', '0:00'), 
                 font=("Consolas", 11)).grid(
            row=4, column=1, sticky=tk.W, padx=20, pady=5)
        
        # Ø Zeit pro Frage
        ttk.Label(grid, text="Ø Zeit/Frage:", font=("Consolas", 11, "bold")).grid(
            row=5, column=0, sticky=tk.W, pady=5)
        avg_time = self.stats.get('avg_time_per_question', 0)
        ttk.Label(grid, text=f"{avg_time:.1f}s", 
                 font=("Consolas", 11)).grid(
            row=5, column=1, sticky=tk.W, padx=20, pady=5)
        
        # Motivationstext
        motivation_text = self._get_motivation_text(accuracy)
        motivation_label = ttk.Label(main_frame, text=motivation_text, 
                                    font=("Consolas", 10, "italic"), 
                                    foreground="#00D9FF", wraplength=450)
        motivation_label.pack(pady=(0, 20))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Weiter trainieren", 
                  command=self.destroy).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Neuen Timer starten", 
                  command=self._restart_timer).pack(side=tk.LEFT, padx=5)
    
    def _get_motivation_text(self, accuracy):
        """Gibt motivierenden Text basierend auf Genauigkeit zurück"""
        if accuracy >= 90:
            return "🎉 Hervorragend! Du beherrschst das Material sehr gut!"
        elif accuracy >= 80:
            return "👍 Sehr gut! Weiter so!"
        elif accuracy >= 70:
            return "💪 Gute Arbeit! Mit etwas Übung wirst du noch besser!"
        elif accuracy >= 60:
            return "📚 Nicht schlecht! Wiederhole die schwachen Bereiche."
        else:
            return "🔄 Bleib dran! Übung macht den Meister!"
    
    def _restart_timer(self):
        """Startet einen neuen Timer"""
        self.destroy()
        # Timer-Dialog wird vom Hauptfenster neu geöffnet
        if hasattr(self.master, '_show_timer_dialog'):
            self.master._show_timer_dialog()

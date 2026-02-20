"""
Statistics View - Zeigt Statistiken und Analysen
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Any, Optional, List
from src.events.event_bus import EventBus

class StatisticsView:
    """
    View für Statistik-Anzeige
    Zeigt Lern-Statistiken und Performance-Daten an
    """
    
    def __init__(self, parent: tk.Widget, event_bus: Optional[EventBus] = None):
        self.parent = parent
        self.event_bus = event_bus
        
        self.setup_ui()
    
    def setup_ui(self):
        """Erstellt die UI-Komponenten"""
        self.main_frame = ttk.Frame(self.parent)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self._create_live_section()  # NEU: Live-Tracking
        self._create_overall_section()
        self._create_modules_section()
        self._create_trend_section()
    
    def _create_live_section(self):
        """Erstellt den Live-Tracking-Bereich"""
        live_frame = ttk.LabelFrame(self.main_frame, text="⚡ LIVE SESSION MONITOR", padding=15)
        live_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Grid für Live-Stats
        live_grid = ttk.Frame(live_frame)
        live_grid.pack(fill=tk.X)
        
        # Fragen beantwortet
        ttk.Label(live_grid, text="Beantwortet:", font=("Consolas", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=2)
        self.live_answered_label = ttk.Label(live_grid, text="0", foreground="#00D9FF")  # Cyan statt Blau
        self.live_answered_label.grid(row=0, column=1, sticky=tk.W, padx=10)
        
        # Richtig
        ttk.Label(live_grid, text="Richtig:", font=("Consolas", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=2)
        self.live_correct_label = ttk.Label(live_grid, text="0", foreground="#00FF41")  # Matrix-Grün
        self.live_correct_label.grid(row=1, column=1, sticky=tk.W, padx=10)
        
        # Falsch
        ttk.Label(live_grid, text="Falsch:", font=("Consolas", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=2)
        self.live_incorrect_label = ttk.Label(live_grid, text="0", foreground="#FF0000")  # Rot
        self.live_incorrect_label.grid(row=2, column=1, sticky=tk.W, padx=10)
        
        # Genauigkeit
        ttk.Label(live_grid, text="Genauigkeit:", font=("Consolas", 10, "bold")).grid(row=3, column=0, sticky=tk.W, pady=2)
        self.live_accuracy_label = ttk.Label(live_grid, text="0.0%", font=("Consolas", 10, "bold"))
        self.live_accuracy_label.grid(row=3, column=1, sticky=tk.W, padx=10)
    
    def _create_overall_section(self):
        """Erstellt den Gesamt-Statistik-Bereich"""
        overall_frame = ttk.LabelFrame(self.main_frame, text="� Gesamtstatistiken (Alle Sitzungen)", padding=15)
        overall_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Gesamt-Statistiken
        overall_grid = ttk.Frame(overall_frame)
        overall_grid.pack(fill=tk.X)
        
        ttk.Label(overall_grid, text="Sitzungen:", font=("Consolas", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=2)
        self.overall_sessions_label = ttk.Label(overall_grid, text="0", foreground="#00D9FF")
        self.overall_sessions_label.grid(row=0, column=1, sticky=tk.W, padx=10)
        
        ttk.Label(overall_grid, text="Richtig (gesamt):", font=("Consolas", 10, "bold")).grid(row=0, column=2, sticky=tk.W, pady=2, padx=(20, 0))
        self.overall_correct_label = ttk.Label(overall_grid, text="0", foreground="#00FF41")
        self.overall_correct_label.grid(row=0, column=3, sticky=tk.W, padx=10)
        
        ttk.Label(overall_grid, text="Falsch (gesamt):", font=("Consolas", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=2)
        self.overall_wrong_label = ttk.Label(overall_grid, text="0", foreground="#FF0000")
        self.overall_wrong_label.grid(row=1, column=1, sticky=tk.W, padx=10)
        
        ttk.Label(overall_grid, text="Fragen (gesamt):", font=("Consolas", 10, "bold")).grid(row=1, column=2, sticky=tk.W, pady=2, padx=(20, 0))
        self.overall_total_label = ttk.Label(overall_grid, text="0", foreground="#00D9FF")
        self.overall_total_label.grid(row=1, column=3, sticky=tk.W, padx=10)
        
        ttk.Label(overall_grid, text="Genauigkeit (gesamt):", font=("Consolas", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=2)
        self.overall_accuracy_label = ttk.Label(overall_grid, text="0.0%", font=("Consolas", 10, "bold"))
        self.overall_accuracy_label.grid(row=2, column=1, sticky=tk.W, padx=10)
        
        ttk.Label(overall_grid, text="Ø Zeit/Frage:", font=("Consolas", 10, "bold")).grid(row=2, column=2, sticky=tk.W, pady=2, padx=(20, 0))
        self.overall_avg_time_label = ttk.Label(overall_grid, text="0.0s", foreground="#00D9FF")
        self.overall_avg_time_label.grid(row=2, column=3, sticky=tk.W, padx=10)
    
    def _create_modules_section(self):
        """Erstellt den Modul-Statistik-Bereich"""
        modules_frame = ttk.LabelFrame(self.main_frame, text="🎯 MODULE PERFORMANCE", padding=15)
        modules_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Scrollable Treeview
        tree_frame = ttk.Frame(modules_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.modules_tree = ttk.Treeview(
            tree_frame,
            columns=("correct", "total", "accuracy"),
            show="tree headings",
            yscrollcommand=scrollbar.set,
            height=8
        )
        self.modules_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.modules_tree.yview)
        
        # Spalten konfigurieren
        self.modules_tree.heading("#0", text="Modul")
        self.modules_tree.heading("correct", text="Richtig")
        self.modules_tree.heading("total", text="Gesamt")
        self.modules_tree.heading("accuracy", text="Genauigkeit")
        
        self.modules_tree.column("#0", width=200)
        self.modules_tree.column("correct", width=80, anchor=tk.CENTER)
        self.modules_tree.column("total", width=80, anchor=tk.CENTER)
        self.modules_tree.column("accuracy", width=100, anchor=tk.CENTER)
    
    def _create_trend_section(self):
        """Erstellt den Trend-Analyse-Bereich"""
        trend_frame = ttk.LabelFrame(self.main_frame, text="🔍 ERWEITERTE ANALYSE", padding=15)
        trend_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Antwortoptionen-Verteilung
        options_label = ttk.Label(trend_frame, text="Richtige Antworten nach Option:", font=("Consolas", 10, "bold"))
        options_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.options_frame = ttk.Frame(trend_frame)
        self.options_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.option_labels = {}
        # Erste Reihe: A-F
        row1 = ttk.Frame(self.options_frame)
        row1.pack(fill=tk.X, pady=2)
        for option in ['A', 'B', 'C', 'D', 'E', 'F']:
            frame = ttk.Frame(row1)
            frame.pack(side=tk.LEFT, padx=5)
            
            ttk.Label(frame, text=f"{option}:", font=("Consolas", 9, "bold")).pack(side=tk.LEFT)
            label = ttk.Label(frame, text="0", foreground="#00D9FF")
            label.pack(side=tk.LEFT, padx=5)
            self.option_labels[option] = label
        
        # Zweite Reihe: G-K
        row2 = ttk.Frame(self.options_frame)
        row2.pack(fill=tk.X, pady=2)
        for option in ['G', 'H', 'I', 'J', 'K']:
            frame = ttk.Frame(row2)
            frame.pack(side=tk.LEFT, padx=5)
            
            ttk.Label(frame, text=f"{option}:", font=("Consolas", 9, "bold")).pack(side=tk.LEFT)
            label = ttk.Label(frame, text="0", foreground="#00D9FF")
            label.pack(side=tk.LEFT, padx=5)
            self.option_labels[option] = label
        
        # Schwachstellen
        ttk.Separator(trend_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        weak_label = ttk.Label(trend_frame, text="⚠️ Schwachstellen (< 50% Genauigkeit):", font=("Consolas", 10, "bold"))
        weak_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.weak_questions_label = ttk.Label(trend_frame, text="Keine Schwachstellen", foreground="#00FF41")
        self.weak_questions_label.pack(anchor=tk.W)
        
        # Schwachstellen-Details Frame (wird bei Bedarf gefüllt)
        self.weak_details_frame = ttk.Frame(trend_frame)
        self.weak_details_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.trend_label = ttk.Label(
            trend_frame,
            text="Noch keine Daten vorhanden",
            font=("Arial", 9, "italic")
        )
        self.trend_label.pack()
    
    def update_overall_stats(self, stats: Dict[str, Any]):
        """
        Aktualisiert die Gesamt-Statistiken (über alle Sitzungen)
        
        Args:
            stats: Dictionary mit Statistik-Daten
        """
        self.overall_sessions_label.config(text=str(stats.get('total_sessions', 0)))
        self.overall_total_label.config(text=str(stats.get('total_questions', 0)))
        self.overall_correct_label.config(text=str(stats.get('total_correct', 0)))
        self.overall_wrong_label.config(text=str(stats.get('total_wrong', 0)))
        
        accuracy = stats.get('overall_accuracy', 0.0)
        self.overall_accuracy_label.config(text=f"{accuracy:.1f}%")
        
        # Farbe basierend auf Accuracy
        if accuracy >= 80:
            self.overall_accuracy_label.config(foreground="#00FF41")  # Matrix-Grün
        elif accuracy >= 60:
            self.overall_accuracy_label.config(foreground="#FFA500")  # Orange
        else:
            self.overall_accuracy_label.config(foreground="#FF0000")  # Rot
        
        avg_time = stats.get('avg_time_per_question', 0.0)
        self.overall_avg_time_label.config(text=f"{avg_time:.1f}s")
    
    def update_module_stats(self, module_stats: Dict[str, Dict[str, Any]]):
        """
        Aktualisiert die Modul-Statistiken
        
        Args:
            module_stats: Dictionary mit Modul-Statistiken
        """
        # Treeview leeren
        for item in self.modules_tree.get_children():
            self.modules_tree.delete(item)
        
        # Module hinzufügen
        for module, stats in sorted(module_stats.items()):
            correct = stats.get('correct', 0)
            total = stats.get('total', 0)
            accuracy = stats.get('accuracy', 0.0)
            
            # Tag basierend auf Accuracy
            if accuracy >= 80:
                tag = 'good'
            elif accuracy >= 60:
                tag = 'medium'
            else:
                tag = 'poor'
            
            self.modules_tree.insert(
                "",
                tk.END,
                text=module,
                values=(correct, total, f"{accuracy:.1f}%"),
                tags=(tag,)
            )
        
        # Tags konfigurieren
        self.modules_tree.tag_configure('good', foreground='green')
        self.modules_tree.tag_configure('medium', foreground='orange')
        self.modules_tree.tag_configure('poor', foreground='red')
    
    def update_trend(self, trend: list, improvement: float):
        """
        Aktualisiert den Trend
        
        Args:
            trend: Liste von Accuracy-Werten
            improvement: Verbesserung in Prozentpunkten
        """
        if not trend:
            self.trend_label.config(text="Noch keine Daten vorhanden")
            return
        
        # Trend-Text erstellen
        trend_str = " → ".join([f"{t:.0f}%" for t in trend[-5:]])  # Letzte 5 Sessions
        
        if improvement > 0:
            trend_text = f"📈 Verbesserung: +{improvement:.1f}% | {trend_str}"
            color = "green"
        elif improvement < 0:
            trend_text = f"📉 Verschlechterung: {improvement:.1f}% | {trend_str}"
            color = "red"
        else:
            trend_text = f"➡️ Stabil | {trend_str}"
            color = "blue"
        
        self.trend_label.config(text=trend_text, foreground=color, font=("Arial", 9))
    
    def update_view(self, data: Dict[str, Any]):
        """
        Aktualisiert die gesamte View
        
        Args:
            data: Dictionary mit allen Statistik-Daten
        """
        if 'overall' in data:
            self.update_overall_stats(data['overall'])
        
        if 'modules' in data:
            self.update_module_stats(data['modules'])
        
        if 'accuracy_trend' in data:
            trend = data.get('accuracy_trend', [])
            improvement = data.get('improvement', 0.0)
            self.update_trend(trend, improvement)
        
        # Erweiterte Statistiken
        if 'answer_options' in data:
            self.update_answer_options(data['answer_options'])
        
        if 'weak_questions' in data:
            self.update_weak_questions(data['weak_questions'])
        
        if 'weak_details' in data:
            self.update_weak_details(data['weak_details'])
    
    def update_answer_options(self, option_stats: Dict[str, int]):
        """Aktualisiert Antwortoptionen-Statistik"""
        for option, count in option_stats.items():
            if option in self.option_labels:
                self.option_labels[option].config(text=str(count))
    
    def update_weak_questions(self, weak_count: int):
        """Aktualisiert Schwachstellen-Anzeige"""
        if weak_count == 0:
            self.weak_questions_label.config(
                text="✓ Keine Schwachstellen gefunden!",
                foreground="#00FF41"
            )
        else:
            self.weak_questions_label.config(
                text=f"⚠️ {weak_count} Fragen mit < 50% Genauigkeit",
                foreground="#FFA500"
            )
    
    def update_weak_details(self, weak_details: List[Dict[str, Any]]):
        """Zeigt Details zu Schwachstellen"""
        # Lösche alte Details
        for widget in self.weak_details_frame.winfo_children():
            widget.destroy()
        
        if not weak_details:
            return
        
        # Zeige Top 5 Schwachstellen
        for i, detail in enumerate(weak_details[:5]):
            q_num = detail.get('question_number', '?')
            accuracy = detail.get('accuracy', 0)
            correct = detail.get('correct', 0)
            total = detail.get('total', 0)
            
            detail_text = f"  • Frage {q_num}: {accuracy:.0f}% ({correct}/{total})"
            
            label = ttk.Label(
                self.weak_details_frame,
                text=detail_text,
                font=("Consolas", 9),
                foreground="#FFA500"
            )
            label.pack(anchor=tk.W, pady=1)
    
    def update_live_stats(self, live_stats: Dict[str, Any], module_stats: Dict[str, Any]):
        """
        Aktualisiert Live-Statistiken während des Quiz
        
        Args:
            live_stats: Aktuelle Session-Statistiken
            module_stats: Modul-Statistiken der aktuellen Session
        """
        # Aktualisiere Live-Labels
        total = live_stats.get('total_questions', 0)
        correct = live_stats.get('correct_answers', 0)
        incorrect = total - correct
        accuracy = live_stats.get('accuracy', 0.0)
        
        self.live_answered_label.config(text=str(total))
        self.live_correct_label.config(text=str(correct))
        self.live_incorrect_label.config(text=str(incorrect))
        self.live_accuracy_label.config(text=f"{accuracy:.1f}%")
        
        # Färbe Genauigkeit basierend auf Performance (Cyber-Security Farben)
        if accuracy >= 80:
            self.live_accuracy_label.config(foreground="#00FF41")  # Matrix-Grün
        elif accuracy >= 60:
            self.live_accuracy_label.config(foreground="#FFA500")  # Orange
        else:
            self.live_accuracy_label.config(foreground="#FF0000")  # Rot
    
    def cleanup(self):
        """Räumt Ressourcen auf"""
        for item in self.modules_tree.get_children():
            self.modules_tree.delete(item)

"""
Global Statistics Model - Verwaltet persistente Statistiken über alle Sitzungen
"""

import json
import os
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path


class GlobalStatistics:
    """
    Verwaltet persistente Statistiken über alle Sitzungen hinweg
    Speichert Daten in JSON-Datei
    """
    
    def __init__(self, storage_path: str = None):
        """
        Args:
            storage_path: Pfad zur JSON-Datei (default: data/global_statistics.json)
        """
        if storage_path is None:
            # Standard-Pfad im data-Verzeichnis
            base_dir = Path(__file__).parent.parent.parent
            self.storage_path = base_dir / "data" / "global_statistics.json"
        else:
            self.storage_path = Path(storage_path)
        
        # Statistik-Daten
        self.total_sessions = 0
        self.total_questions = 0
        self.total_correct = 0
        self.total_wrong = 0
        self.total_time_seconds = 0.0
        
        # Session-Historie (letzte 100 Sessions)
        self.session_history: List[Dict[str, Any]] = []
        
        # Modul-Performance über alle Sitzungen
        self.module_performance: Dict[str, Dict[str, int]] = {}
        
        # Erste und letzte Nutzung
        self.first_used: str = None
        self.last_used: str = None
        
        # Lade existierende Daten
        self.load()
    
    def add_session(self, session_data: Dict[str, Any]):
        """
        Fügt eine abgeschlossene Session zu den Gesamtstatistiken hinzu
        
        Args:
            session_data: Dictionary mit Session-Daten
                - questions_answered: Anzahl beantworteter Fragen
                - correct_answers: Anzahl richtiger Antworten
                - wrong_answers: Anzahl falscher Antworten
                - duration_seconds: Dauer in Sekunden
                - module_performance: Dict mit Modul-Performance
                - accuracy: Genauigkeit in Prozent
        """
        self.total_sessions += 1
        self.total_questions += session_data.get('questions_answered', 0)
        self.total_correct += session_data.get('correct_answers', 0)
        self.total_wrong += session_data.get('wrong_answers', 0)
        self.total_time_seconds += session_data.get('duration_seconds', 0.0)
        
        # Aktualisiere Zeitstempel
        now = datetime.now().isoformat()
        if self.first_used is None:
            self.first_used = now
        self.last_used = now
        
        # Füge zur Session-Historie hinzu (behalte nur letzte 100)
        session_summary = {
            'timestamp': now,
            'questions': session_data.get('questions_answered', 0),
            'correct': session_data.get('correct_answers', 0),
            'accuracy': session_data.get('accuracy', 0.0),
            'duration': session_data.get('duration_seconds', 0.0)
        }
        self.session_history.append(session_summary)
        if len(self.session_history) > 100:
            self.session_history = self.session_history[-100:]
        
        # Aktualisiere Modul-Performance
        module_perf = session_data.get('module_performance', {})
        for module, perf in module_perf.items():
            if module not in self.module_performance:
                self.module_performance[module] = {'correct': 0, 'total': 0}
            
            self.module_performance[module]['correct'] += perf.get('correct', 0)
            self.module_performance[module]['total'] += perf.get('total', 0)
        
        # Speichere nach jeder Session
        self.save()
    
    def get_overall_accuracy(self) -> float:
        """
        Berechnet die Gesamtgenauigkeit
        
        Returns:
            Genauigkeit in Prozent (0-100)
        """
        if self.total_questions == 0:
            return 0.0
        return (self.total_correct / self.total_questions) * 100
    
    def get_average_time_per_question(self) -> float:
        """
        Berechnet die durchschnittliche Zeit pro Frage
        
        Returns:
            Zeit in Sekunden
        """
        if self.total_questions == 0:
            return 0.0
        return self.total_time_seconds / self.total_questions
    
    def get_average_session_duration(self) -> float:
        """
        Berechnet die durchschnittliche Session-Dauer
        
        Returns:
            Zeit in Sekunden
        """
        if self.total_sessions == 0:
            return 0.0
        return self.total_time_seconds / self.total_sessions
    
    def get_module_statistics(self) -> Dict[str, Dict[str, Any]]:
        """
        Gibt Statistiken pro Modul zurück
        
        Returns:
            Dictionary mit Modul-Statistiken
        """
        module_stats = {}
        
        for module, perf in self.module_performance.items():
            total = perf['total']
            correct = perf['correct']
            accuracy = (correct / total * 100) if total > 0 else 0.0
            
            module_stats[module] = {
                'correct': correct,
                'total': total,
                'accuracy': accuracy
            }
        
        return module_stats
    
    def get_recent_sessions(self, count: int = 10) -> List[Dict[str, Any]]:
        """
        Gibt die letzten N Sessions zurück
        
        Args:
            count: Anzahl der Sessions
            
        Returns:
            Liste von Session-Summaries
        """
        return self.session_history[-count:] if len(self.session_history) >= count else self.session_history
    
    def get_accuracy_trend(self, last_n_sessions: int = 10) -> List[float]:
        """
        Gibt den Accuracy-Trend der letzten N Sessions zurück
        
        Args:
            last_n_sessions: Anzahl der Sessions
            
        Returns:
            Liste von Accuracy-Werten
        """
        recent = self.get_recent_sessions(last_n_sessions)
        return [s['accuracy'] for s in recent]
    
    def get_statistics_summary(self) -> Dict[str, Any]:
        """
        Gibt eine umfassende Zusammenfassung zurück
        
        Returns:
            Dictionary mit allen Statistiken
        """
        return {
            'total_sessions': self.total_sessions,
            'total_questions': self.total_questions,
            'total_correct': self.total_correct,
            'total_wrong': self.total_wrong,
            'overall_accuracy': self.get_overall_accuracy(),
            'total_time_seconds': self.total_time_seconds,
            'avg_time_per_question': self.get_average_time_per_question(),
            'avg_session_duration': self.get_average_session_duration(),
            'first_used': self.first_used,
            'last_used': self.last_used,
            'module_performance': self.get_module_statistics(),
            'accuracy_trend': self.get_accuracy_trend()
        }
    
    def reset(self):
        """Setzt alle Statistiken zurück"""
        self.total_sessions = 0
        self.total_questions = 0
        self.total_correct = 0
        self.total_wrong = 0
        self.total_time_seconds = 0.0
        self.session_history.clear()
        self.module_performance.clear()
        self.first_used = None
        self.last_used = None
        self.save()
    
    def save(self):
        """Speichert die Statistiken in JSON-Datei"""
        try:
            # Erstelle Verzeichnis falls nicht vorhanden
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                'total_sessions': self.total_sessions,
                'total_questions': self.total_questions,
                'total_correct': self.total_correct,
                'total_wrong': self.total_wrong,
                'total_time_seconds': self.total_time_seconds,
                'session_history': self.session_history,
                'module_performance': self.module_performance,
                'first_used': self.first_used,
                'last_used': self.last_used
            }
            
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            print(f"Fehler beim Speichern der Statistiken: {e}")
    
    def load(self):
        """Lädt die Statistiken aus JSON-Datei"""
        try:
            if self.storage_path.exists():
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.total_sessions = data.get('total_sessions', 0)
                self.total_questions = data.get('total_questions', 0)
                self.total_correct = data.get('total_correct', 0)
                self.total_wrong = data.get('total_wrong', 0)
                self.total_time_seconds = data.get('total_time_seconds', 0.0)
                self.session_history = data.get('session_history', [])
                self.module_performance = data.get('module_performance', {})
                self.first_used = data.get('first_used')
                self.last_used = data.get('last_used')
        
        except Exception as e:
            print(f"Fehler beim Laden der Statistiken: {e}")
            # Bei Fehler mit leeren Daten starten
    
    def to_dict(self) -> Dict[str, Any]:
        """Konvertiert zu Dictionary"""
        return self.get_statistics_summary()
    
    def __repr__(self) -> str:
        return f"GlobalStatistics(sessions={self.total_sessions}, questions={self.total_questions}, accuracy={self.get_overall_accuracy():.1f}%)"

"""
Statistics Controller - Steuert Statistik-Funktionalität
"""

from typing import List, Dict, Any, Optional
from src.models.session import Session
from src.models.global_statistics import GlobalStatistics
from src.events.event_bus import EventBus
from src.events.events import StatisticsUpdatedEvent
from .base_controller import BaseController


class StatisticsController(BaseController):
    """
    Controller für Statistik-Funktionalität
    Verwaltet und analysiert Session-Daten
    """
    
    def __init__(self, event_bus: Optional[EventBus] = None):
        super().__init__(event_bus)
        
        self.sessions: List[Session] = []
        self.current_session: Optional[Session] = None  # Aktuelle laufende Session
        
        # Persistente Gesamtstatistiken
        self.global_stats = GlobalStatistics()
        
        # Detaillierte Fragen-Statistiken (aus Original)
        self.question_stats: Dict[str, Dict[str, Any]] = {}  # question_id -> stats
        self.daily_stats: Dict[str, Dict[str, Any]] = {}  # date -> stats
    
    def add_session(self, session: Session):
        """
        Fügt eine Session zu den Statistiken hinzu
        
        Args:
            session: Session-Objekt
        """
        if session and session.validate():
            self.sessions.append(session)
            
            # Füge zur GlobalStatistics hinzu
            session_data = {
                'questions_answered': session.questions_answered,
                'correct_answers': session.correct_answers,
                'wrong_answers': session.wrong_answers,
                'duration_seconds': session.get_duration_seconds(),
                'module_performance': session.module_performance,
                'accuracy': session.get_accuracy()
            }
            self.global_stats.add_session(session_data)
            
            # WICHTIG: Fragen-Statistiken werden bereits während des Quiz via record_answer() erfasst
            # Hier NICHT nochmal aufrufen, sonst Doppelzählung!
            
            self._update_statistics()
    
    def record_answer(self, question_id: str, is_correct: bool):
        """
        Zeichnet eine einzelne Antwort auf (aus Original)
        
        Args:
            question_id: ID der Frage
            is_correct: Ob die Antwort korrekt war
        """
        import time
        from datetime import datetime
        
        # Erstelle neue Session falls keine existiert
        if self.current_session is None:
            self.current_session = Session()
        
        # Aktualisiere aktuelle Session
        self.current_session.questions_answered += 1
        if is_correct:
            self.current_session.correct_answers += 1
        else:
            self.current_session.wrong_answers += 1
        
        # Füge zur Answer-History hinzu
        self.current_session.answer_history.append({
            'question_id': question_id,
            'is_correct': is_correct,
            'timestamp': time.time()
        })
        
        # Fragen-Statistiken initialisieren falls nötig
        if question_id not in self.question_stats:
            self.question_stats[question_id] = {
                'correct': 0,
                'incorrect': 0,
                'last_answered': None,
                'first_answered': time.time()
            }
        
        # Statistiken aktualisieren
        question_stat = self.question_stats[question_id]
        if is_correct:
            question_stat['correct'] += 1
        else:
            question_stat['incorrect'] += 1
        
        question_stat['last_answered'] = time.time()
        
        # Tägliche Statistiken aktualisieren
        today = datetime.now().strftime('%Y-%m-%d')
        if today not in self.daily_stats:
            self.daily_stats[today] = {
                'correct': 0,
                'incorrect': 0,
                'time_spent': 0
            }
        
        if is_correct:
            self.daily_stats[today]['correct'] += 1
        else:
            self.daily_stats[today]['incorrect'] += 1
    
    def get_overall_statistics(self) -> Dict[str, Any]:
        """
        Gibt Gesamt-Statistiken über alle Sessions zurück (inkl. persistente Daten)
        
        Returns:
            Dictionary mit Statistiken
        """
        # Verwende GlobalStatistics für persistente Daten
        return self.global_stats.get_statistics_summary()
    
    def get_module_statistics(self) -> Dict[str, Dict[str, Any]]:
        """
        Gibt Statistiken pro Modul zurück (inkl. persistente Daten)
        
        Returns:
            Dictionary mit Modul-Statistiken
        """
        # Verwende GlobalStatistics für persistente Modul-Daten
        return self.global_stats.get_module_statistics()
    
    def get_weak_modules(self, threshold: float = 70.0) -> List[str]:
        """
        Gibt Module zurück bei denen die Genauigkeit unter dem Threshold liegt
        
        Args:
            threshold: Schwellwert in Prozent (default: 70%)
            
        Returns:
            Liste von Modul-Namen
        """
        module_stats = self.get_module_statistics()
        weak = []
        
        for module, stats in module_stats.items():
            if stats['accuracy'] < threshold:
                weak.append(module)
        
        return weak
    
    def get_strong_modules(self, threshold: float = 90.0) -> List[str]:
        """
        Gibt Module zurück bei denen die Genauigkeit über dem Threshold liegt
        
        Args:
            threshold: Schwellwert in Prozent (default: 90%)
            
        Returns:
            Liste von Modul-Namen
        """
        module_stats = self.get_module_statistics()
        strong = []
        
        for module, stats in module_stats.items():
            if stats['accuracy'] >= threshold:
                strong.append(module)
        
        return strong
    
    def get_recent_sessions(self, count: int = 5) -> List[Session]:
        """
        Gibt die letzten N Sessions zurück
        
        Args:
            count: Anzahl der Sessions
            
        Returns:
            Liste von Sessions
        """
        return self.sessions[-count:] if len(self.sessions) >= count else self.sessions
    
    def get_session_by_id(self, session_id: str) -> Optional[Session]:
        """
        Gibt eine Session anhand ihrer ID zurück
        
        Args:
            session_id: Session-ID
            
        Returns:
            Session oder None
        """
        for session in self.sessions:
            if session.session_id == session_id:
                return session
        return None
    
    def get_accuracy_trend(self, last_n_sessions: int = 10) -> List[float]:
        """
        Gibt den Accuracy-Trend der letzten N Sessions zurück (inkl. persistente Daten)
        
        Args:
            last_n_sessions: Anzahl der Sessions
            
        Returns:
            Liste von Accuracy-Werten
        """
        # Verwende GlobalStatistics für persistente Trend-Daten
        return self.global_stats.get_accuracy_trend(last_n_sessions)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Gibt eine umfassende Performance-Zusammenfassung zurück
        
        Returns:
            Dictionary mit Performance-Daten
        """
        overall = self.get_overall_statistics()
        module_stats = self.get_module_statistics()
        weak_modules = self.get_weak_modules()
        strong_modules = self.get_strong_modules()
        trend = self.get_accuracy_trend()
        
        return {
            'overall': overall,
            'modules': module_stats,
            'weak_modules': weak_modules,
            'strong_modules': strong_modules,
            'accuracy_trend': trend,
            'improvement': self._calculate_improvement(trend)
        }
    
    def clear_statistics(self):
        """Löscht alle Statistiken (inkl. persistente Daten)"""
        self.sessions.clear()
        self.global_stats.reset()
        self._update_statistics()
    
    def _calculate_improvement(self, trend: List[float]) -> float:
        """
        Berechnet die Verbesserung zwischen erster und letzter Session
        
        Args:
            trend: Liste von Accuracy-Werten
            
        Returns:
            Verbesserung in Prozentpunkten
        """
        if len(trend) < 2:
            return 0.0
        
        return trend[-1] - trend[0]
    
    def get_question_performance(self, question_ids: List[str] = None) -> List[Dict[str, Any]]:
        """
        Gibt die Leistung für spezifische Fragen zurück (aus Original)
        
        Args:
            question_ids: Liste von Fragen-IDs (None = alle)
            
        Returns:
            Liste von Performance-Dicts
        """
        if question_ids is None:
            question_ids = list(self.question_stats.keys())
        
        performance = []
        for q_id in question_ids:
            if q_id in self.question_stats:
                stats = self.question_stats[q_id]
                total = stats['correct'] + stats['incorrect']
                accuracy = (stats['correct'] / max(total, 1)) * 100
                
                performance.append({
                    'question_id': q_id,
                    'correct': stats['correct'],
                    'incorrect': stats['incorrect'],
                    'total_attempts': total,
                    'accuracy': accuracy,
                    'last_answered': stats.get('last_answered'),
                    'first_answered': stats.get('first_answered')
                })
        
        return performance
    
    def get_weak_questions(self, min_attempts: int = 2, max_accuracy: float = 50.0) -> List[str]:
        """
        Gibt IDs von Fragen zurück, bei denen der Benutzer schwach ist (aus Original)
        
        Args:
            min_attempts: Mindestanzahl Versuche
            max_accuracy: Maximale Genauigkeit in %
            
        Returns:
            Liste von Fragen-IDs
        """
        weak_questions = []
        
        for q_id, stats in self.question_stats.items():
            total = stats['correct'] + stats['incorrect']
            if total >= min_attempts:
                accuracy = (stats['correct'] / total) * 100
                if accuracy <= max_accuracy:
                    weak_questions.append(q_id)
        
        return weak_questions
    
    def get_weak_question_details(self, questions: List = None, min_attempts: int = 2, max_accuracy: float = 50.0) -> List[Dict[str, Any]]:
        """
        Gibt detaillierte Informationen zu Schwachstellen zurück
        
        Args:
            questions: Liste aller Fragen
            min_attempts: Mindestanzahl Versuche
            max_accuracy: Maximale Genauigkeit in %
            
        Returns:
            Liste von Detail-Dicts sortiert nach Genauigkeit
        """
        weak_details = []
        
        # Erstelle Mapping: question_id -> question_number
        question_map = {str(q.id): q.question_number for q in questions} if questions else {}
        
        for q_id, stats in self.question_stats.items():
            total = stats['correct'] + stats['incorrect']
            if total >= min_attempts:
                accuracy = (stats['correct'] / total) * 100
                if accuracy <= max_accuracy:
                    weak_details.append({
                        'question_id': q_id,
                        'question_number': question_map.get(q_id, '?'),
                        'correct': stats['correct'],
                        'incorrect': stats['incorrect'],
                        'total': total,
                        'accuracy': accuracy
                    })
        
        # Sortiere nach Genauigkeit (schlechteste zuerst)
        weak_details.sort(key=lambda x: x['accuracy'])
        
        return weak_details
    
    def get_answer_option_stats(self, questions: List = None) -> Dict[str, int]:
        """
        Analysiert welche Antwortoptionen (A, B, C, D) wie oft richtig sind (aus Original)
        
        Args:
            questions: Liste aller Fragen (um correct_answers zu ermitteln)
            
        Returns:
            Dict mit Anzahl pro Option
        """
        option_counts = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'E': 0, 'F': 0, 'G': 0, 'H': 0, 'I': 0, 'J': 0, 'K': 0}
        
        if not questions:
            return option_counts
        
        # Erstelle Mapping: question_id -> correct_answers
        question_map = {str(q.id): q.correct_answers for q in questions}
        
        # Zähle richtige Antworten basierend auf question_stats
        for q_id, stats in self.question_stats.items():
            if stats['correct'] > 0 and q_id in question_map:
                # Für jede richtige Antwort, zähle die korrekten Optionen
                correct_answers = question_map[q_id]
                for opt in correct_answers:
                    if opt in option_counts:
                        option_counts[opt] += stats['correct']
        
        return option_counts
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Gibt Statistiken der aktuellen Session zurück (V3.2 Kompatibilität)"""
        if not self.current_session:
            return {
                'correct': 0,
                'incorrect': 0,
                'total_answered': 0,
                'accuracy': 0.0,
                'duration_formatted': '0s'
            }
        
        duration_seconds = self.current_session.get_duration_seconds()
        
        return {
            'correct': self.current_session.correct_answers,
            'incorrect': self.current_session.wrong_answers,
            'total_answered': self.current_session.questions_answered,
            'accuracy': self.current_session.get_accuracy(),
            'duration_formatted': self._format_duration(duration_seconds)
        }
    
    def get_overall_stats(self) -> Dict[str, Any]:
        """Gibt Gesamtstatistiken zurück (V3.2 Kompatibilität)"""
        overall = self.get_overall_statistics()
        
        # Kumulative Daten aus question_stats berechnen
        qs_correct = 0
        qs_incorrect = 0
        unique_answered = len(self.question_stats)
        for q_id, stats in self.question_stats.items():
            qs_correct += stats.get('correct', 0)
            qs_incorrect += stats.get('incorrect', 0)
        qs_total = qs_correct + qs_incorrect
        qs_accuracy = (qs_correct / qs_total * 100) if qs_total > 0 else 0.0
        
        return {
            'total_sessions': overall['total_sessions'],
            'total_correct': overall['total_correct'],
            'total_incorrect': overall['total_wrong'],
            'overall_accuracy': overall['overall_accuracy'],
            'total_time_formatted': self._format_duration(overall['total_time_seconds']),
            'average_session_time': overall['total_time_seconds'] / max(overall['total_sessions'], 1),
            # Kumulative Statistiken aus question_stats
            'qs_correct': qs_correct,
            'qs_incorrect': qs_incorrect,
            'qs_total': qs_total,
            'qs_accuracy': qs_accuracy,
            'unique_answered': unique_answered,
        }
    
    def get_answer_distribution(self, questions: List = None) -> Dict[str, int]:
        """Gibt Verteilung der richtigen Antworten zurück (V3.2 Kompatibilität)"""
        distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'E': 0, 'F': 0, 'G': 0, 'H': 0}
        
        if not questions:
            return distribution
        
        # Zähle wie oft jede Option als richtige Antwort vorkommt
        for question in questions:
            # Hole correct_answers aus der Frage
            correct_answers = []
            if hasattr(question, 'correct_answers'):
                correct_answers = question.correct_answers
            elif isinstance(question, dict):
                correct_answers = question.get('correct_answers', [])
            
            # Zähle jede richtige Antwort
            for answer in correct_answers:
                if answer in distribution:
                    distribution[answer] += 1
        
        return distribution
    
    def get_unanswered_questions(self, all_question_ids: List[str]) -> List[str]:
        """Gibt IDs von unbeantworteten Fragen zurück"""
        answered_ids = set(self.question_stats.keys())
        return [q_id for q_id in all_question_ids if q_id not in answered_ids]
    
    def get_rarely_answered_questions(self, all_question_ids: List[str], max_attempts: int = 1) -> List[str]:
        """Gibt IDs von selten beantworteten Fragen zurück"""
        rarely = []
        for q_id in all_question_ids:
            if q_id in self.question_stats:
                total = self.question_stats[q_id]['correct'] + self.question_stats[q_id]['incorrect']
                if total <= max_attempts:
                    rarely.append(q_id)
            else:
                rarely.append(q_id)  # Nicht beantwortet = selten
        return rarely
    
    def get_correctly_answered_questions(self, all_question_ids: List[str]) -> List[str]:
        """Gibt IDs von richtig beantworteten Fragen zurück"""
        correct = []
        for q_id in all_question_ids:
            if q_id in self.question_stats:
                stats = self.question_stats[q_id]
                if stats['correct'] > 0 and stats['incorrect'] == 0:
                    correct.append(q_id)
        return correct
    
    def get_incorrectly_answered_questions(self, all_question_ids: List[str]) -> List[str]:
        """Gibt IDs von falsch beantworteten Fragen zurück"""
        incorrect = []
        for q_id in all_question_ids:
            if q_id in self.question_stats:
                stats = self.question_stats[q_id]
                if stats['incorrect'] > 0:
                    incorrect.append(q_id)
        return incorrect
    
    def reset_session(self):
        """Setzt die aktuelle Session zurück"""
        if self.current_session:
            self.current_session = None
        self._update_statistics()
    
    def reset_all(self):
        """Löscht alle Statistiken permanent"""
        self.sessions.clear()
        self.current_session = None
        self.question_stats.clear()
        self.daily_stats.clear()
        self.global_stats.reset()
        self._update_statistics()
    
    def _format_duration(self, seconds: float) -> str:
        """Formatiert Dauer in lesbares Format"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            return f"{hours}h {minutes}m"
    
    def _update_statistics(self):
        """Publiziert Statistics-Update Event"""
        overall = self.get_overall_statistics()
        
        self.publish_event(StatisticsUpdatedEvent(
            total_questions=overall['total_questions'],
            correct_count=overall['total_correct'],
            wrong_count=overall['total_wrong'],
            accuracy=overall['overall_accuracy']
        ))

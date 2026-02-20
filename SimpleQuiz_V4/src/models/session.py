"""
Session Model - Verwaltet eine Lern-Session
"""

from typing import Dict, Any, List, Set
from datetime import datetime, timedelta
from .base_model import BaseModel
from .question import Question
import uuid


class Session(BaseModel):
    """
    Verwaltet eine Lern-Session mit Tracking und Statistiken
    """
    
    def __init__(self, session_id: str = None):
        """
        Args:
            session_id: Eindeutige Session-ID (wird generiert wenn None)
        """
        self.session_id = session_id or str(uuid.uuid4())
        self.start_time = datetime.now()
        self.end_time: datetime = None
        
        # Tracking
        self.questions_answered = 0
        self.correct_answers = 0
        self.wrong_answers = 0
        self.modules_covered: Set[str] = set()
        
        # Detaillierte Antwort-Historie
        self.answer_history: List[Dict[str, Any]] = []
        
        # Performance pro Modul
        self.module_performance: Dict[str, Dict[str, int]] = {}  # module -> {correct, total}
    
    def add_answer(
        self,
        question: Question,
        user_answers: List[str],
        is_correct: bool,
        time_taken_seconds: float = 0
    ):
        """
        Fügt eine Antwort zur Session hinzu
        
        Args:
            question: Die beantwortete Frage
            user_answers: User-Antworten
            is_correct: Ob die Antwort korrekt war
            time_taken_seconds: Zeit in Sekunden für die Antwort
        """
        self.questions_answered += 1
        
        if is_correct:
            self.correct_answers += 1
        else:
            self.wrong_answers += 1
        
        # Modul tracken
        if question.module:
            self.modules_covered.add(question.module)
            
            # Modul-Performance aktualisieren
            if question.module not in self.module_performance:
                self.module_performance[question.module] = {'correct': 0, 'total': 0}
            
            self.module_performance[question.module]['total'] += 1
            if is_correct:
                self.module_performance[question.module]['correct'] += 1
        
        # Antwort-Historie
        self.answer_history.append({
            'question_id': question.id,
            'question_number': question.question_number,
            'user_answers': user_answers,
            'correct_answers': question.correct_answers,
            'is_correct': is_correct,
            'time_taken': time_taken_seconds,
            'timestamp': datetime.now().isoformat(),
            'module': question.module
        })
    
    def end_session(self):
        """Beendet die Session"""
        self.end_time = datetime.now()
    
    def get_duration(self) -> timedelta:
        """
        Gibt die Dauer der Session zurück
        
        Returns:
            Dauer als timedelta
        """
        end = self.end_time or datetime.now()
        return end - self.start_time
    
    def get_duration_seconds(self) -> float:
        """Gibt die Dauer in Sekunden zurück"""
        return self.get_duration().total_seconds()
    
    def get_accuracy(self) -> float:
        """
        Berechnet die Genauigkeit in Prozent
        
        Returns:
            Genauigkeit (0-100)
        """
        if self.questions_answered == 0:
            return 0.0
        return (self.correct_answers / self.questions_answered) * 100
    
    def get_module_accuracy(self, module: str) -> float:
        """
        Berechnet die Genauigkeit für ein bestimmtes Modul
        
        Args:
            module: Modul-Name
            
        Returns:
            Genauigkeit (0-100)
        """
        if module not in self.module_performance:
            return 0.0
        
        perf = self.module_performance[module]
        if perf['total'] == 0:
            return 0.0
        
        return (perf['correct'] / perf['total']) * 100
    
    def get_weak_modules(self, threshold: float = 70.0) -> List[str]:
        """
        Gibt Module zurück bei denen die Genauigkeit unter dem Threshold liegt
        
        Args:
            threshold: Schwellwert in Prozent (default: 70%)
            
        Returns:
            Liste von Modul-Namen
        """
        weak = []
        for module in self.modules_covered:
            if self.get_module_accuracy(module) < threshold:
                weak.append(module)
        return weak
    
    def get_average_time_per_question(self) -> float:
        """
        Berechnet die durchschnittliche Zeit pro Frage
        
        Returns:
            Zeit in Sekunden
        """
        if not self.answer_history:
            return 0.0
        
        total_time = sum(answer['time_taken'] for answer in self.answer_history)
        return total_time / len(self.answer_history)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Gibt umfassende Statistiken zurück
        
        Returns:
            Dictionary mit Statistiken
        """
        return {
            'session_id': self.session_id,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration_seconds': self.get_duration_seconds(),
            'questions_answered': self.questions_answered,
            'correct_answers': self.correct_answers,
            'wrong_answers': self.wrong_answers,
            'accuracy': self.get_accuracy(),
            'modules_covered': list(self.modules_covered),
            'module_performance': self.module_performance,
            'weak_modules': self.get_weak_modules(),
            'avg_time_per_question': self.get_average_time_per_question()
        }
    
    def is_active(self) -> bool:
        """Prüft ob die Session noch aktiv ist"""
        return self.end_time is None
    
    def to_dict(self) -> Dict[str, Any]:
        """Konvertiert die Session zu einem Dictionary"""
        return {
            'session_id': self.session_id,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'questions_answered': self.questions_answered,
            'correct_answers': self.correct_answers,
            'wrong_answers': self.wrong_answers,
            'modules_covered': list(self.modules_covered),
            'answer_history': self.answer_history,
            'module_performance': self.module_performance
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Session':
        """Erstellt eine Session-Instanz aus einem Dictionary"""
        session = cls(session_id=data.get('session_id'))
        
        session.start_time = datetime.fromisoformat(data['start_time'])
        if data.get('end_time'):
            session.end_time = datetime.fromisoformat(data['end_time'])
        
        session.questions_answered = data.get('questions_answered', 0)
        session.correct_answers = data.get('correct_answers', 0)
        session.wrong_answers = data.get('wrong_answers', 0)
        session.modules_covered = set(data.get('modules_covered', []))
        session.answer_history = data.get('answer_history', [])
        session.module_performance = data.get('module_performance', {})
        
        return session
    
    def validate(self) -> bool:
        """Validiert die Session"""
        # Session-ID muss vorhanden sein
        if not self.session_id:
            return False
        
        # Start-Zeit muss vorhanden sein
        if not self.start_time:
            return False
        
        # End-Zeit darf nicht vor Start-Zeit liegen
        if self.end_time and self.end_time < self.start_time:
            return False
        
        # Antwort-Counts müssen konsistent sein
        if self.questions_answered != (self.correct_answers + self.wrong_answers):
            return False
        
        return True
    
    def __repr__(self) -> str:
        status = "active" if self.is_active() else "ended"
        return f"Session(id={self.session_id[:8]}..., questions={self.questions_answered}, accuracy={self.get_accuracy():.1f}%, status={status})"

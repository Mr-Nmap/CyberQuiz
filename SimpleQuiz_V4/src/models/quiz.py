"""
Quiz Model - Verwaltet eine Quiz-Session
"""

from typing import List, Dict, Any, Optional
import random
from .base_model import BaseModel
from .question import Question


class Quiz(BaseModel):
    """
    Verwaltet eine Quiz-Session mit Fragen und User-Antworten
    """
    
    def __init__(
        self,
        questions: List[Question],
        mode: str = 'sequential',
        shuffle_options: bool = False
    ):
        """
        Args:
            questions: Liste von Fragen
            mode: 'sequential' oder 'random'
            shuffle_options: Ob Antwortoptionen gemischt werden sollen
        """
        self.questions = questions.copy()
        self.mode = mode
        self.shuffle_options = shuffle_options
        self.current_index = 0
        self.user_answers: Dict[int, List[str]] = {}  # question_id -> answers
        
        # Bei Random-Mode: Fragen mischen
        if mode == 'random':
            random.shuffle(self.questions)
        
        # Bei shuffle_options: Optionen jeder Frage mischen
        if shuffle_options:
            for question in self.questions:
                random.shuffle(question.options)
    
    def get_current_question(self) -> Optional[Question]:
        """Gibt die aktuelle Frage zurück"""
        if 0 <= self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None
    
    def get_question_by_index(self, index: int) -> Optional[Question]:
        """Gibt eine Frage anhand des Index zurück"""
        if 0 <= index < len(self.questions):
            return self.questions[index]
        return None
    
    def submit_answer(self, answers: List[str]) -> bool:
        """
        Speichert die Antwort für die aktuelle Frage
        
        Args:
            answers: Liste von Antwort-IDs
            
        Returns:
            True wenn die Antwort korrekt ist
        """
        current = self.get_current_question()
        if not current:
            return False
        
        self.user_answers[current.id] = answers
        return current.is_correct(answers)
    
    def next_question(self) -> bool:
        """
        Geht zur nächsten Frage
        
        Returns:
            True wenn es eine nächste Frage gibt
        """
        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            return True
        return False
    
    def previous_question(self) -> bool:
        """
        Geht zur vorherigen Frage
        
        Returns:
            True wenn es eine vorherige Frage gibt
        """
        if self.current_index > 0:
            self.current_index -= 1
            return True
        return False
    
    def go_to_question(self, index: int) -> bool:
        """
        Springt zu einer bestimmten Frage
        
        Args:
            index: Index der Frage (0-basiert)
            
        Returns:
            True wenn erfolgreich
        """
        if 0 <= index < len(self.questions):
            self.current_index = index
            return True
        return False
    
    def is_completed(self) -> bool:
        """Prüft ob alle Fragen beantwortet wurden"""
        return len(self.user_answers) == len(self.questions)
    
    def get_score(self) -> tuple[int, int]:
        """
        Berechnet den Score
        
        Returns:
            Tuple (richtige_antworten, gesamt_fragen)
        """
        correct = 0
        for question in self.questions:
            if question.id in self.user_answers:
                user_answer = self.user_answers[question.id]
                if question.is_correct(user_answer):
                    correct += 1
        
        return correct, len(self.questions)
    
    def get_accuracy(self) -> float:
        """
        Berechnet die Genauigkeit in Prozent
        
        Returns:
            Genauigkeit (0-100)
        """
        correct, total = self.get_score()
        if total == 0:
            return 0.0
        return (correct / total) * 100
    
    def get_answered_count(self) -> int:
        """Gibt die Anzahl beantworteter Fragen zurück"""
        return len(self.user_answers)
    
    def get_unanswered_questions(self) -> List[Question]:
        """Gibt alle unbeantworteten Fragen zurück"""
        return [q for q in self.questions if q.id not in self.user_answers]
    
    def get_correct_questions(self) -> List[Question]:
        """Gibt alle richtig beantworteten Fragen zurück"""
        correct = []
        for question in self.questions:
            if question.id in self.user_answers:
                if question.is_correct(self.user_answers[question.id]):
                    correct.append(question)
        return correct
    
    def get_wrong_questions(self) -> List[Question]:
        """Gibt alle falsch beantworteten Fragen zurück"""
        wrong = []
        for question in self.questions:
            if question.id in self.user_answers:
                if not question.is_correct(self.user_answers[question.id]):
                    wrong.append(question)
        return wrong
    
    def reset(self):
        """Setzt das Quiz zurück"""
        self.current_index = 0
        self.user_answers.clear()
        
        # Bei Random-Mode: Neu mischen
        if self.mode == 'random':
            random.shuffle(self.questions)
    
    def get_progress(self) -> float:
        """
        Gibt den Fortschritt in Prozent zurück
        
        Returns:
            Fortschritt (0-100)
        """
        if not self.questions:
            return 0.0
        return (self.get_answered_count() / len(self.questions)) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Konvertiert das Quiz zu einem Dictionary"""
        return {
            'questions': [q.to_dict() for q in self.questions],
            'mode': self.mode,
            'shuffle_options': self.shuffle_options,
            'current_index': self.current_index,
            'user_answers': {str(k): v for k, v in self.user_answers.items()}
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Quiz':
        """Erstellt eine Quiz-Instanz aus einem Dictionary"""
        questions = [Question.from_dict(q) for q in data.get('questions', [])]
        
        quiz = cls(
            questions=questions,
            mode=data.get('mode', 'sequential'),
            shuffle_options=data.get('shuffle_options', False)
        )
        
        quiz.current_index = data.get('current_index', 0)
        
        # User answers wiederherstellen
        user_answers_data = data.get('user_answers', {})
        quiz.user_answers = {int(k): v for k, v in user_answers_data.items()}
        
        return quiz
    
    def validate(self) -> bool:
        """Validiert das Quiz"""
        # Muss mindestens eine Frage haben
        if not self.questions:
            return False
        
        # Alle Fragen müssen valide sein
        for question in self.questions:
            if not question.validate():
                return False
        
        # Mode muss gültig sein
        if self.mode not in ['sequential', 'random']:
            return False
        
        return True
    
    def __repr__(self) -> str:
        return f"Quiz(questions={len(self.questions)}, mode={self.mode}, progress={self.get_progress():.1f}%)"

"""
Quiz Controller - Steuert Quiz-Logik und verbindet Models mit Views
"""

from typing import List, Optional, Callable
from src.models.question import Question
from src.models.quiz import Quiz
from src.models.session import Session
from src.events.event_bus import EventBus
from src.events.events import (
    QuizStartedEvent, QuizCompletedEvent, QuizResetEvent,
    QuestionChangedEvent, QuestionAnsweredEvent, QuestionMarkedEvent,
    SessionStartedEvent, SessionEndedEvent
)
from .base_controller import BaseController
import time


class QuizController(BaseController):
    """
    Controller für Quiz-Funktionalität
    Verwaltet Quiz-Sessions, Fragen-Navigation und Antwort-Verarbeitung
    """
    
    def __init__(self, event_bus: Optional[EventBus] = None):
        super().__init__(event_bus)
        
        self.current_quiz: Optional[Quiz] = None
        self.current_session: Optional[Session] = None
        self.question_start_time: float = 0
        
        # Filter und Modi
        self.filter_mode: str = 'all'  # 'all', 'favorites', 'wrong', 'weak', 'unanswered'
        self.random_mode: bool = False
        self.shuffle_answers: bool = False
        
        # Favoriten
        self.favorites: set = set()  # Set von Fragen-IDs
        
        # Callbacks für UI-Updates (optional)
        self.on_question_changed: Optional[Callable] = None
        self.on_answer_submitted: Optional[Callable] = None
        self.on_quiz_completed: Optional[Callable] = None
    
    def start_quiz(
        self,
        questions: List[Question],
        mode: str = 'sequential',
        shuffle_options: bool = False
    ) -> bool:
        """
        Startet ein neues Quiz
        
        Args:
            questions: Liste von Fragen
            mode: 'sequential' oder 'random'
            shuffle_options: Ob Antwortoptionen gemischt werden sollen
            
        Returns:
            True wenn erfolgreich gestartet
        """
        if not questions:
            return False
        
        # Erstelle Quiz und Session
        self.current_quiz = Quiz(questions, mode, shuffle_options)
        self.current_session = Session()
        
        # Validiere Quiz
        if not self.current_quiz.validate():
            self.current_quiz = None
            self.current_session = None
            return False
        
        # Events publizieren
        self.publish_event(QuizStartedEvent(
            question_count=len(questions),
            mode=mode
        ))
        
        self.publish_event(SessionStartedEvent(
            session_id=self.current_session.session_id
        ))
        
        # Erste Frage laden
        self._load_current_question()
        
        return True
    
    def change_questions(
        self,
        questions: List[Question],
        mode: str = 'sequential',
        shuffle_options: bool = False
    ) -> bool:
        """
        Wechselt die Fragen OHNE die Session zurückzusetzen.
        Wird bei Filter-Wechsel und Random-Toggle verwendet.
        """
        if not questions:
            return False
        
        # Nur Quiz wechseln, Session bleibt erhalten
        self.current_quiz = Quiz(questions, mode, shuffle_options)
        
        if not self.current_quiz.validate():
            self.current_quiz = None
            return False
        
        # Erste Frage laden
        self._load_current_question()
        
        return True
    
    def submit_answer(self, answers: List[str]) -> bool:
        """
        Verarbeitet eine Antwort für die aktuelle Frage
        
        Args:
            answers: Liste von Antwort-IDs (z.B. ['A', 'B'])
            
        Returns:
            True wenn die Antwort korrekt ist
        """
        if not self.current_quiz or not self.current_session:
            return False
        
        current_question = self.current_quiz.get_current_question()
        if not current_question:
            return False
        
        # Zeit berechnen
        time_taken = time.time() - self.question_start_time if self.question_start_time > 0 else 0
        
        # Antwort prüfen und speichern
        is_correct = self.current_quiz.submit_answer(answers)
        
        # Session aktualisieren
        self.current_session.add_answer(
            question=current_question,
            user_answers=answers,
            is_correct=is_correct,
            time_taken_seconds=time_taken
        )
        
        # Event publizieren
        self.publish_event(QuestionAnsweredEvent(
            question_id=current_question.id,
            user_answers=answers,
            correct_answers=current_question.correct_answers,
            is_correct=is_correct
        ))
        
        # Callback aufrufen
        if self.on_answer_submitted:
            self.on_answer_submitted(current_question, answers, is_correct)
        
        return is_correct
    
    def next_question(self) -> bool:
        """
        Geht zur nächsten Frage
        
        Returns:
            True wenn es eine nächste Frage gibt
        """
        if not self.current_quiz:
            return False
        
        if self.current_quiz.next_question():
            self._load_current_question()
            return True
        else:
            # Quiz abgeschlossen
            self._complete_quiz()
            return False
    
    def previous_question(self) -> bool:
        """
        Geht zur vorherigen Frage
        
        Returns:
            True wenn es eine vorherige Frage gibt
        """
        if not self.current_quiz:
            return False
        
        if self.current_quiz.previous_question():
            self._load_current_question()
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
        if not self.current_quiz:
            return False
        
        if self.current_quiz.go_to_question(index):
            self._load_current_question()
            return True
        return False
    
    def mark_question(self, question_id: int, mark_type: str):
        """
        Markiert eine Frage (z.B. als Favorit)
        
        Args:
            question_id: ID der Frage
            mark_type: 'favorite', 'wrong', 'correct'
        """
        self.publish_event(QuestionMarkedEvent(
            question_id=question_id,
            mark_type=mark_type
        ))
    
    def reset_quiz(self):
        """Setzt das aktuelle Quiz zurück"""
        if not self.current_quiz:
            return
        
        self.current_quiz.reset()
        
        # Neue Session starten
        if self.current_session:
            self.current_session.end_session()
        
        self.current_session = Session()
        
        self.publish_event(QuizResetEvent())
        self.publish_event(SessionStartedEvent(
            session_id=self.current_session.session_id
        ))
        
        self._load_current_question()
    
    def get_current_question(self) -> Optional[Question]:
        """Gibt die aktuelle Frage zurück"""
        if not self.current_quiz:
            return None
        return self.current_quiz.get_current_question()
    
    def can_go_previous(self) -> bool:
        """Prüft ob es eine vorherige Frage gibt"""
        if not self.current_quiz:
            return False
        return self.current_quiz.current_index > 0
    
    def can_go_next(self) -> bool:
        """Prüft ob es eine nächste Frage gibt"""
        if not self.current_quiz:
            return False
        return self.current_quiz.current_index < len(self.current_quiz.questions) - 1
    
    def get_progress(self) -> dict:
        """
        Gibt Fortschritts-Informationen zurück
        
        Returns:
            Dictionary mit Fortschritts-Daten
        """
        if not self.current_quiz:
            return {
                'current_index': 0,
                'total_questions': 0,
                'answered_count': 0,
                'progress_percent': 0.0
            }
        
        return {
            'current_index': self.current_quiz.current_index,
            'total_questions': len(self.current_quiz.questions),
            'answered_count': self.current_quiz.get_answered_count(),
            'progress_percent': self.current_quiz.get_progress()
        }
    
    def get_score(self) -> dict:
        """
        Gibt den aktuellen Score zurück
        
        Returns:
            Dictionary mit Score-Daten
        """
        if not self.current_session:
            return {'correct': 0, 'total': 0, 'accuracy': 0.0}
        
        total = self.current_session.questions_answered
        correct = self.current_session.correct_answers
        accuracy = (correct / total * 100) if total > 0 else 0.0
        
        return {
            'correct': correct,
            'total': total,
            'accuracy': accuracy
        }
    
    def toggle_favorite(self, question_id: str) -> bool:
        """
        Markiert/Entmarkiert eine Frage als Favorit
        
        Args:
            question_id: ID der Frage
            
        Returns:
            True wenn jetzt Favorit, False wenn nicht mehr
        """
        if question_id in self.favorites:
            self.favorites.remove(question_id)
            return False
        else:
            self.favorites.add(question_id)
            return True
    
    def is_favorite(self, question_id: str) -> bool:
        """Prüft ob eine Frage ein Favorit ist"""
        return question_id in self.favorites
    
    def set_filter_mode(self, mode: str):
        """Setzt den Filter-Modus"""
        self.filter_mode = mode
    
    def set_random_mode(self, enabled: bool):
        """Aktiviert/Deaktiviert Random-Modus"""
        self.random_mode = enabled
    
    def set_shuffle_answers(self, enabled: bool):
        """Aktiviert/Deaktiviert Antwort-Shuffle"""
        self.shuffle_answers = enabled
    
    def get_session_statistics(self) -> dict:
        """Gibt Session-Statistiken zurück"""
        if not self.current_session:
            return {}
        
        return self.current_session.get_statistics()
    
    def is_quiz_active(self) -> bool:
        """Prüft ob ein Quiz aktiv ist"""
        return self.current_quiz is not None
    
    def _load_current_question(self):
        """Lädt die aktuelle Frage und publiziert Event"""
        if not self.current_quiz:
            return
        
        current = self.current_quiz.get_current_question()
        if not current:
            return
        
        # Zeit zurücksetzen
        self.question_start_time = time.time()
        
        # Event publizieren
        self.publish_event(QuestionChangedEvent(
            question_id=current.id,
            question_index=self.current_quiz.current_index,
            total_questions=len(self.current_quiz.questions)
        ))
        
        # Callback aufrufen
        if self.on_question_changed:
            self.on_question_changed(current)
    
    def _complete_quiz(self):
        """Schließt das Quiz ab"""
        if not self.current_quiz or not self.current_session:
            return
        
        # Session beenden
        self.current_session.end_session()
        
        # Score berechnen
        correct, total = self.current_quiz.get_score()
        
        # Events publizieren
        self.publish_event(QuizCompletedEvent(
            correct_count=correct,
            total_count=total,
            duration_seconds=self.current_session.get_duration_seconds()
        ))
        
        self.publish_event(SessionEndedEvent(
            session_id=self.current_session.session_id,
            duration_seconds=self.current_session.get_duration_seconds()
        ))
        
        # Callback aufrufen
        if self.on_quiz_completed:
            self.on_quiz_completed(correct, total)

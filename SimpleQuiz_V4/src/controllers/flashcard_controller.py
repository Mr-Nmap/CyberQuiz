"""
Flashcard Controller - Steuert Lernkarten-Funktionalität
"""

from typing import List, Optional, Callable
from src.models.question import Question
from src.events.event_bus import EventBus
from src.events.events import QuestionChangedEvent, QuestionMarkedEvent
from .base_controller import BaseController
import random


class FlashcardController(BaseController):
    """
    Controller für Flashcard/Lernkarten-Modus
    Zeigt Fragen als Lernkarten an
    """
    
    def __init__(self, event_bus: Optional[EventBus] = None):
        super().__init__(event_bus)
        
        self.questions: List[Question] = []
        self.current_index: int = 0
        self.show_answer: bool = False
        self.known_questions: set = set()
        self.unknown_questions: set = set()
        
        # Callbacks
        self.on_card_changed: Optional[Callable] = None
        self.on_answer_revealed: Optional[Callable] = None
    
    def load_cards(self, questions: List[Question], shuffle: bool = False):
        """
        Lädt Lernkarten
        
        Args:
            questions: Liste von Fragen
            shuffle: Ob Karten gemischt werden sollen
        """
        self.questions = questions.copy()
        self.current_index = 0
        self.show_answer = False
        
        if shuffle:
            random.shuffle(self.questions)
        
        self._load_current_card()
    
    def get_current_card(self) -> Optional[Question]:
        """Gibt die aktuelle Karte zurück"""
        if 0 <= self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None
    
    def can_go_previous(self) -> bool:
        """Prüft ob es eine vorherige Karte gibt"""
        return self.current_index > 0
    
    def can_go_next(self) -> bool:
        """Prüft ob es eine nächste Karte gibt"""
        return self.current_index < len(self.questions) - 1
    
    def reveal_answer(self):
        """Zeigt die Antwort der aktuellen Karte"""
        self.show_answer = True
        
        if self.on_answer_revealed:
            current = self.get_current_card()
            if current:
                self.on_answer_revealed(current)
    
    def mark_known(self):
        """Markiert die aktuelle Karte als bekannt"""
        current = self.get_current_card()
        if current:
            self.known_questions.add(current.id)
            self.unknown_questions.discard(current.id)
            
            self.publish_event(QuestionMarkedEvent(
                question_id=current.id,
                mark_type='known'
            ))
    
    def mark_unknown(self):
        """Markiert die aktuelle Karte als unbekannt"""
        current = self.get_current_card()
        if current:
            self.unknown_questions.add(current.id)
            self.known_questions.discard(current.id)
            
            self.publish_event(QuestionMarkedEvent(
                question_id=current.id,
                mark_type='unknown'
            ))
    
    def next_card(self) -> bool:
        """
        Geht zur nächsten Karte
        
        Returns:
            True wenn es eine nächste Karte gibt
        """
        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            self.show_answer = False
            self._load_current_card()
            return True
        return False
    
    def previous_card(self) -> bool:
        """
        Geht zur vorherigen Karte
        
        Returns:
            True wenn es eine vorherige Karte gibt
        """
        if self.current_index > 0:
            self.current_index -= 1
            self.show_answer = False
            self._load_current_card()
            return True
        return False
    
    def go_to_card(self, index: int) -> bool:
        """
        Springt zu einer bestimmten Karte
        
        Args:
            index: Index der Karte (0-basiert)
            
        Returns:
            True wenn erfolgreich
        """
        if 0 <= index < len(self.questions):
            self.current_index = index
            self.show_answer = False
            self._load_current_card()
            return True
        return False
    
    def filter_unknown(self):
        """Filtert nur unbekannte Karten"""
        unknown = [q for q in self.questions if q.id in self.unknown_questions]
        if unknown:
            self.load_cards(unknown)
    
    def get_progress(self) -> dict:
        """
        Gibt Fortschritts-Informationen zurück
        
        Returns:
            Dictionary mit Fortschritts-Daten
        """
        return {
            'current_index': self.current_index,
            'total_cards': len(self.questions),
            'known_count': len(self.known_questions),
            'unknown_count': len(self.unknown_questions),
            'progress_percent': (len(self.known_questions) / len(self.questions) * 100) if self.questions else 0
        }
    
    def reset(self):
        """Setzt den Fortschritt zurück"""
        self.current_index = 0
        self.show_answer = False
        self.known_questions.clear()
        self.unknown_questions.clear()
        self._load_current_card()
    
    def _load_current_card(self):
        """Lädt die aktuelle Karte und publiziert Event"""
        current = self.get_current_card()
        if not current:
            return
        
        self.publish_event(QuestionChangedEvent(
            question_id=current.id,
            question_index=self.current_index,
            total_questions=len(self.questions)
        ))
        
        if self.on_card_changed:
            self.on_card_changed(current)

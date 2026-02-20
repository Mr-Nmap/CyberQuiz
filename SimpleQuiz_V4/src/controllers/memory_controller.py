"""
Memory Controller - Steuert die Memory-Spiel-Logik
"""

from typing import List, Optional, Callable, Tuple
from src.models.question import Question
import random


class MemoryController:
    """
    Controller für das Memory-Spiel
    Wählt Fragen aus und bereitet Karten-Paare vor
    """
    
    def __init__(self):
        self.all_questions: List[Question] = []
        self.used_question_ids: set = set()
        self.current_round: int = 0
        self.total_matches: int = 0
        self.total_attempts: int = 0
        self.pairs_per_round: int = 6  # Default: 4×3 Grid
    
    def load_questions(self, questions: List[Question]):
        """Lädt alle verfügbaren Fragen"""
        self.all_questions = [q for q in questions if q.options and q.correct_answers]
        self.used_question_ids.clear()
        self.current_round = 0
        self.total_matches = 0
        self.total_attempts = 0
    
    def set_grid_size(self, grid_key: str):
        """Setzt die Grid-Größe und damit die Anzahl Paare pro Runde"""
        from src.views.memory_view import MemoryView
        if grid_key in MemoryView.GRID_SIZES:
            _, pairs, _, _ = MemoryView.GRID_SIZES[grid_key]
            self.pairs_per_round = pairs
    
    def start_new_round(self) -> List[Tuple[str, str, int]]:
        """
        Startet eine neue Runde und gibt Karten-Daten zurück.
        
        Returns:
            Liste von (frage_text, antwort_text, question_id) Tupeln
        """
        self.current_round += 1
        
        # Wähle Fragen aus, die noch nicht verwendet wurden
        available = [q for q in self.all_questions if q.id not in self.used_question_ids]
        
        # Wenn nicht genug übrig, setze zurück
        if len(available) < self.pairs_per_round:
            self.used_question_ids.clear()
            available = self.all_questions.copy()
        
        # Wähle zufällige Fragen
        selected = random.sample(available, min(self.pairs_per_round, len(available)))
        
        # Merke verwendete Fragen
        for q in selected:
            self.used_question_ids.add(q.id)
        
        # Erstelle Karten-Daten
        card_data = []
        for question in selected:
            # Frage-Text
            q_text = question.question_text
            
            # Antwort-Text: Nur die richtigen Antworten
            correct_texts = question.get_correct_option_texts()
            if correct_texts:
                a_text = " | ".join(f"{aid}: {text}" 
                                   for aid, text in zip(question.correct_answers, correct_texts))
            else:
                a_text = ", ".join(question.correct_answers)
            
            card_data.append((q_text, a_text, question.id))
        
        return card_data
    
    def on_round_complete(self, matches: int, attempts: int):
        """Wird aufgerufen wenn eine Runde abgeschlossen ist"""
        self.total_matches += matches
        self.total_attempts += attempts
    
    def get_stats(self) -> dict:
        """Gibt Gesamtstatistiken zurück"""
        return {
            'current_round': self.current_round,
            'total_matches': self.total_matches,
            'total_attempts': self.total_attempts,
            'questions_remaining': len(self.all_questions) - len(self.used_question_ids),
            'efficiency': (self.total_matches / self.total_attempts * 100) if self.total_attempts > 0 else 0
        }
    
    def reset(self):
        """Setzt alles zurück"""
        self.used_question_ids.clear()
        self.current_round = 0
        self.total_matches = 0
        self.total_attempts = 0

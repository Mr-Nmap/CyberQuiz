"""
Question Filter - Filtert Fragen basierend auf verschiedenen Kriterien
"""

from typing import List, Set
from src.models.question import Question


class QuestionFilter:
    """
    Filtert Fragen basierend auf verschiedenen Kriterien
    """
    
    @staticmethod
    def filter_all(questions: List[Question]) -> List[Question]:
        """Gibt alle Fragen zurück"""
        return questions.copy()
    
    @staticmethod
    def filter_favorites(questions: List[Question], favorites: Set[str]) -> List[Question]:
        """
        Filtert nur Favoriten-Fragen
        
        Args:
            questions: Liste aller Fragen
            favorites: Set von Fragen-IDs die Favoriten sind
            
        Returns:
            Liste von Favoriten-Fragen
        """
        return [q for q in questions if str(q.id) in favorites]
    
    @staticmethod
    def filter_wrong(questions: List[Question], question_stats: dict) -> List[Question]:
        """
        Filtert Fragen die mindestens einmal falsch beantwortet wurden
        
        Args:
            questions: Liste aller Fragen
            question_stats: Dictionary mit Fragen-Statistiken
            
        Returns:
            Liste von falsch beantworteten Fragen
        """
        wrong_ids = set()
        for q_id, stats in question_stats.items():
            if stats.get('incorrect', 0) > 0:
                wrong_ids.add(q_id)
        
        return [q for q in questions if str(q.id) in wrong_ids]
    
    @staticmethod
    def filter_weak(questions: List[Question], question_stats: dict, 
                   min_attempts: int = 2, max_accuracy: float = 50.0) -> List[Question]:
        """
        Filtert Schwachstellen (< 50% Genauigkeit)
        
        Args:
            questions: Liste aller Fragen
            question_stats: Dictionary mit Fragen-Statistiken
            min_attempts: Mindestanzahl Versuche
            max_accuracy: Maximale Genauigkeit in %
            
        Returns:
            Liste von Schwachstellen-Fragen
        """
        weak_ids = set()
        for q_id, stats in question_stats.items():
            total = stats.get('correct', 0) + stats.get('incorrect', 0)
            if total >= min_attempts:
                accuracy = (stats.get('correct', 0) / total) * 100
                if accuracy <= max_accuracy:
                    weak_ids.add(q_id)
        
        return [q for q in questions if str(q.id) in weak_ids]
    
    @staticmethod
    def filter_unanswered(questions: List[Question], question_stats: dict) -> List[Question]:
        """
        Filtert noch nicht beantwortete Fragen
        
        Args:
            questions: Liste aller Fragen
            question_stats: Dictionary mit Fragen-Statistiken
            
        Returns:
            Liste von unbeantworteten Fragen
        """
        answered_ids = set(question_stats.keys())
        return [q for q in questions if str(q.id) not in answered_ids]
    
    @staticmethod
    def apply_filter(questions: List[Question], filter_mode: str, 
                    favorites: Set[str] = None, question_stats: dict = None) -> List[Question]:
        """
        Wendet den gewählten Filter an
        
        Args:
            questions: Liste aller Fragen
            filter_mode: 'all', 'favorites', 'wrong', 'weak', 'unanswered'
            favorites: Set von Favoriten-IDs
            question_stats: Dictionary mit Fragen-Statistiken
            
        Returns:
            Gefilterte Fragenliste
        """
        if filter_mode == 'all':
            return QuestionFilter.filter_all(questions)
        elif filter_mode == 'favorites':
            return QuestionFilter.filter_favorites(questions, favorites or set())
        elif filter_mode == 'wrong':
            return QuestionFilter.filter_wrong(questions, question_stats or {})
        elif filter_mode == 'weak':
            return QuestionFilter.filter_weak(questions, question_stats or {})
        elif filter_mode == 'unanswered':
            return QuestionFilter.filter_unanswered(questions, question_stats or {})
        else:
            return questions.copy()

"""
Question Model - Repräsentiert eine einzelne Frage
"""

from typing import List, Dict, Any, Optional
from .base_model import BaseModel


class Option:
    """Einzelne Antwortoption"""
    
    def __init__(self, id: str, text: str):
        self.id = id
        self.text = text
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Option':
        return cls(
            id=data['id'],
            text=data['text']
        )
    
    def __repr__(self) -> str:
        return f"Option(id={self.id!r}, text={self.text[:20]!r}...)"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Option):
            return False
        return self.id == other.id and self.text == other.text


class Question(BaseModel):
    """
    Repräsentiert eine einzelne Quiz-Frage
    """
    
    def __init__(
        self,
        id: int,
        question_number: int,
        question_text: str,
        options: List[Option],
        correct_answers: List[str],
        explanation: str = "",
        module: str = "",
        question_type: str = "multiple_choice",
        has_screenshot: bool = False,
        merksatz: str = "",
        screenshot_count: int = 0,
        manually_corrected: bool = False
    ):
        self.id = id
        self.question_number = question_number
        self.question_text = question_text
        self.options = options
        self.correct_answers = correct_answers
        self.explanation = explanation
        self.module = module
        self.question_type = question_type
        self.has_screenshot = has_screenshot
        self.merksatz = merksatz
        self.screenshot_count = screenshot_count if screenshot_count > 0 else (1 if has_screenshot else 0)
        self.manually_corrected = manually_corrected
    
    def is_correct(self, user_answers: List[str]) -> bool:
        """
        Prüft ob die User-Antworten korrekt sind
        
        Args:
            user_answers: Liste von Antwort-IDs (z.B. ['A', 'B'])
            
        Returns:
            True wenn alle Antworten korrekt sind
        """
        if not user_answers:
            return False
        
        # Sortiere beide Listen für Vergleich
        sorted_user = sorted(user_answers)
        sorted_correct = sorted(self.correct_answers)
        
        return sorted_user == sorted_correct
    
    def is_multiple_answer(self) -> bool:
        """Prüft ob die Frage mehrere korrekte Antworten hat"""
        return len(self.correct_answers) > 1
    
    def get_option_by_id(self, option_id: str) -> Optional[Option]:
        """
        Gibt eine Option anhand ihrer ID zurück
        
        Args:
            option_id: ID der Option (z.B. 'A')
            
        Returns:
            Option oder None wenn nicht gefunden
        """
        for option in self.options:
            if option.id == option_id:
                return option
        return None
    
    def get_correct_option_texts(self) -> List[str]:
        """Gibt die Texte der korrekten Antworten zurück"""
        texts = []
        for answer_id in self.correct_answers:
            option = self.get_option_by_id(answer_id)
            if option:
                texts.append(option.text)
        return texts
    
    def to_dict(self) -> Dict[str, Any]:
        """Konvertiert die Frage zu einem Dictionary"""
        return {
            'id': self.id,
            'question_number': self.question_number,
            'question_text': self.question_text,
            'options': [opt.to_dict() for opt in self.options],
            'correct_answers': self.correct_answers,
            'explanation': self.explanation,
            'module': self.module,
            'type': self.question_type,
            'has_screenshot': self.has_screenshot,
            'Merksatz': self.merksatz,
            'manually_corrected': self.manually_corrected
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Question':
        """
        Erstellt eine Question-Instanz aus einem Dictionary
        
        Args:
            data: Dictionary mit Fragen-Daten
            
        Returns:
            Question-Instanz
        """
        options = [Option.from_dict(opt) for opt in data.get('options', [])]
        
        return cls(
            id=data.get('id', 0),
            question_number=data.get('question_number', 0),
            question_text=data.get('question_text', ''),
            options=options,
            correct_answers=data.get('correct_answers', []),
            explanation=data.get('explanation', ''),
            module=data.get('module', ''),
            question_type=data.get('type', data.get('question_type', 'multiple_choice')),
            has_screenshot=data.get('has_screenshot', False),
            merksatz=data.get('merksatz', data.get('Merksatz', '')),
            screenshot_count=data.get('screenshot_count', 0),
            manually_corrected=data.get('manually_corrected', False)
        )
    
    def validate(self) -> bool:
        """
        Validiert die Frage
        
        Returns:
            True wenn valide, sonst False
        """
        # Frage muss Text haben
        if not self.question_text or not self.question_text.strip():
            return False
        
        # Muss mindestens 2 Optionen haben
        if len(self.options) < 2:
            return False
        
        # Muss mindestens eine korrekte Antwort haben
        if not self.correct_answers:
            return False
        
        # Alle korrekten Antworten müssen in den Optionen existieren
        option_ids = [opt.id for opt in self.options]
        for answer in self.correct_answers:
            if answer not in option_ids:
                return False
        
        return True
    
    def __repr__(self) -> str:
        return f"Question(id={self.id}, number={self.question_number}, text={self.question_text[:30]!r}...)"

"""
Event Definitions - Alle Event-Typen für die Anwendung
"""

from dataclasses import dataclass, field
from typing import Any, List, Optional
from datetime import datetime


# Quiz Events
@dataclass
class QuizStartedEvent:
    """Event wenn ein Quiz gestartet wird"""
    question_count: int
    mode: str  # 'sequential' oder 'random'
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class QuizCompletedEvent:
    """Event wenn ein Quiz abgeschlossen wird"""
    correct_count: int
    total_count: int
    duration_seconds: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class QuizResetEvent:
    """Event wenn ein Quiz zurückgesetzt wird"""
    timestamp: datetime = field(default_factory=datetime.now)


# Question Events
@dataclass
class QuestionChangedEvent:
    """Event wenn die aktuelle Frage wechselt"""
    question_id: int
    question_index: int
    total_questions: int
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class QuestionAnsweredEvent:
    """Event wenn eine Frage beantwortet wird"""
    question_id: int
    user_answers: List[str]
    correct_answers: List[str]
    is_correct: bool
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class QuestionMarkedEvent:
    """Event wenn eine Frage markiert wird (Favorit/Falsch)"""
    question_id: int
    mark_type: str  # 'favorite', 'wrong', 'correct'
    timestamp: datetime = field(default_factory=datetime.now)


# Statistics Events
@dataclass
class StatisticsUpdatedEvent:
    """Event wenn Statistiken aktualisiert werden"""
    total_questions: int
    correct_count: int
    wrong_count: int
    accuracy: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SessionStartedEvent:
    """Event wenn eine neue Session startet"""
    session_id: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SessionEndedEvent:
    """Event wenn eine Session endet"""
    session_id: str
    duration_seconds: float
    timestamp: datetime = field(default_factory=datetime.now)


# Data Events
@dataclass
class QuestionsLoadedEvent:
    """Event wenn Fragen geladen werden"""
    question_count: int
    source: str  # 'json', 'pdf', etc.
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class QuestionsFilteredEvent:
    """Event wenn Fragen gefiltert werden"""
    filter_type: str  # 'all', 'favorites', 'wrong', 'module'
    filtered_count: int
    timestamp: datetime = field(default_factory=datetime.now)


# UI Events
@dataclass
class TabChangedEvent:
    """Event wenn der Tab wechselt"""
    tab_name: str  # 'quiz', 'flashcard', 'statistics'
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class FontSizeChangedEvent:
    """Event wenn die Schriftgröße ändert"""
    font_size: int
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ThemeChangedEvent:
    """Event wenn das Theme wechselt"""
    is_dark_mode: bool
    timestamp: datetime = field(default_factory=datetime.now)


# Legacy Basis-Klassen für Type-Hints (nicht mehr für Vererbung)
Event = QuizStartedEvent | QuizCompletedEvent | QuestionAnsweredEvent | StatisticsUpdatedEvent
QuizEvent = QuizStartedEvent | QuizCompletedEvent | QuizResetEvent
QuestionEvent = QuestionChangedEvent | QuestionAnsweredEvent | QuestionMarkedEvent
StatisticsEvent = StatisticsUpdatedEvent | SessionStartedEvent | SessionEndedEvent

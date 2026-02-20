#!/usr/bin/env python3
"""
Statistik-Manager für die SimpleQuiz-Anwendung
Verwaltet persistente Statistiken über Lernsitzungen hinweg
"""

import json
import os
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
from resource_path import get_resource_path, get_readable_data_path, get_writable_data_path, copy_resource_to_writable

class StatisticsManager:
    """Verwaltet Lernstatistiken und -fortschritt"""
    
    def __init__(self, stats_file="statistics.json"):
        if os.path.isabs(stats_file):
            # Absoluter Pfad wird direkt verwendet
            self.stats_file = stats_file
        else:
            # Relativer Pfad: Intelligente Pfad-Behandlung für EXE
            filename = os.path.basename(stats_file)
            
            # Beim ersten Start: Eingebettete Datei in beschreibbaren Bereich kopieren (falls vorhanden)
            copy_resource_to_writable(filename)
            
            # Beschreibbaren Pfad für Lesen/Schreiben verwenden
            self.stats_file = get_writable_data_path(filename)
        self.session_start_time = time.time()
        self.session_stats = {
            'correct': 0,
            'incorrect': 0,
            'questions_answered': set(),
            'start_time': self.session_start_time
        }
        
        # Persistente Statistiken laden
        self.persistent_stats = self._load_statistics()
        
        # Sicherstellen, dass das Datenverzeichnis existiert
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        """Stellt sicher, dass das Datenverzeichnis existiert"""
        os.makedirs(os.path.dirname(self.stats_file), exist_ok=True)
    
    def _load_statistics(self) -> Dict[str, Any]:
        """Lädt persistente Statistiken aus der Datei"""
        try:
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return self._create_empty_stats()
        except Exception as e:
            print(f"Fehler beim Laden der Statistiken: {e}")
            return self._create_empty_stats()
    
    def _create_empty_stats(self) -> Dict[str, Any]:
        """Erstellt eine leere Statistik-Struktur"""
        return {
            'total_sessions': 0,
            'total_time_spent': 0,  # in Sekunden
            'total_questions_answered': 0,
            'total_correct': 0,
            'total_incorrect': 0,
            'question_stats': {},  # question_id -> {'correct': int, 'incorrect': int, 'last_answered': timestamp}
            'daily_stats': {},  # date -> {'correct': int, 'incorrect': int, 'time_spent': int}
            'last_session': None
        }
    
    def save_statistics(self):
        """Speichert die Statistiken in der Datei"""
        try:
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(self.persistent_stats, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Fehler beim Speichern der Statistiken: {e}")
            return False
    
    def record_answer(self, question_id: str, is_correct: bool):
        """Zeichnet eine Antwort auf"""
        # Session-Statistiken aktualisieren
        if is_correct:
            self.session_stats['correct'] += 1
        else:
            self.session_stats['incorrect'] += 1
        
        self.session_stats['questions_answered'].add(question_id)
        
        # Persistente Statistiken aktualisieren
        if question_id not in self.persistent_stats['question_stats']:
            self.persistent_stats['question_stats'][question_id] = {
                'correct': 0,
                'incorrect': 0,
                'last_answered': None,
                'first_answered': time.time()
            }
        
        question_stat = self.persistent_stats['question_stats'][question_id]
        if is_correct:
            question_stat['correct'] += 1
            self.persistent_stats['total_correct'] += 1
        else:
            question_stat['incorrect'] += 1
            self.persistent_stats['total_incorrect'] += 1
        
        question_stat['last_answered'] = time.time()
        self.persistent_stats['total_questions_answered'] += 1
        
        # Tägliche Statistiken aktualisieren
        today = datetime.now().strftime('%Y-%m-%d')
        if today not in self.persistent_stats['daily_stats']:
            self.persistent_stats['daily_stats'][today] = {
                'correct': 0,
                'incorrect': 0,
                'time_spent': 0
            }
        
        if is_correct:
            self.persistent_stats['daily_stats'][today]['correct'] += 1
        else:
            self.persistent_stats['daily_stats'][today]['incorrect'] += 1
    
    def end_session(self):
        """Beendet die aktuelle Lernsitzung"""
        session_duration = time.time() - self.session_start_time
        
        # Session-Statistiken zu persistenten Statistiken hinzufügen
        self.persistent_stats['total_sessions'] += 1
        self.persistent_stats['total_time_spent'] += session_duration
        self.persistent_stats['last_session'] = time.time()
        
        # Tägliche Zeit aktualisieren
        today = datetime.now().strftime('%Y-%m-%d')
        if today in self.persistent_stats['daily_stats']:
            self.persistent_stats['daily_stats'][today]['time_spent'] += session_duration
        
        # Speichern
        self.save_statistics()
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Gibt die Statistiken der aktuellen Sitzung zurück"""
        session_duration = time.time() - self.session_start_time
        total_answered = len(self.session_stats['questions_answered'])
        
        return {
            'correct': self.session_stats['correct'],
            'incorrect': self.session_stats['incorrect'],
            'total_answered': total_answered,
            'accuracy': (self.session_stats['correct'] / max(total_answered, 1)) * 100,
            'duration': session_duration,
            'duration_formatted': self._format_duration(session_duration)
        }
    
    def get_overall_stats(self) -> Dict[str, Any]:
        """Gibt die Gesamtstatistiken zurück"""
        total_answered = self.persistent_stats['total_correct'] + self.persistent_stats['total_incorrect']
        
        return {
            'total_sessions': self.persistent_stats['total_sessions'],
            'total_time_spent': self.persistent_stats['total_time_spent'],
            'total_time_formatted': self._format_duration(self.persistent_stats['total_time_spent']),
            'total_questions_answered': total_answered,
            'total_correct': self.persistent_stats['total_correct'],
            'total_incorrect': self.persistent_stats['total_incorrect'],
            'overall_accuracy': (self.persistent_stats['total_correct'] / max(total_answered, 1)) * 100,
            'average_session_time': self.persistent_stats['total_time_spent'] / max(self.persistent_stats['total_sessions'], 1)
        }
    
    def get_question_performance(self, question_ids: List[str] = None) -> List[Dict[str, Any]]:
        """Gibt die Leistung für spezifische Fragen zurück"""
        if question_ids is None:
            question_ids = list(self.persistent_stats['question_stats'].keys())
        
        performance = []
        for q_id in question_ids:
            if q_id in self.persistent_stats['question_stats']:
                stats = self.persistent_stats['question_stats'][q_id]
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
        """Gibt IDs von Fragen zurück, bei denen der Benutzer schwach ist"""
        weak_questions = []
        
        for q_id, stats in self.persistent_stats['question_stats'].items():
            total = stats['correct'] + stats['incorrect']
            if total >= min_attempts:
                accuracy = (stats['correct'] / total) * 100
                if accuracy <= max_accuracy:
                    weak_questions.append(q_id)
        
        return weak_questions
    
    def get_unanswered_questions(self, all_question_ids: List[str]) -> List[str]:
        """Gibt IDs von noch nicht beantworteten Fragen zurück"""
        answered_ids = set(self.persistent_stats['question_stats'].keys())
        return [q_id for q_id in all_question_ids if q_id not in answered_ids]
    
    def get_rarely_answered_questions(self, all_question_ids: List[str], max_attempts: int = 1) -> List[str]:
        """Gibt IDs von selten beantworteten Fragen zurück"""
        rarely_answered = []
        
        for q_id in all_question_ids:
            if q_id in self.persistent_stats['question_stats']:
                stats = self.persistent_stats['question_stats'][q_id]
                total_attempts = stats['correct'] + stats['incorrect']
                if total_attempts <= max_attempts:
                    rarely_answered.append(q_id)
            else:
                # Noch nie beantwortet
                rarely_answered.append(q_id)
        
        return rarely_answered
    
    def get_correctly_answered_questions(self, all_question_ids: List[str]) -> List[str]:
        """Gibt IDs von Fragen zurück, die mindestens einmal richtig beantwortet wurden"""
        correct_questions = []
        
        for q_id in all_question_ids:
            if q_id in self.persistent_stats['question_stats']:
                stats = self.persistent_stats['question_stats'][q_id]
                if stats['correct'] > 0:
                    correct_questions.append(q_id)
        
        return correct_questions
    
    def get_incorrectly_answered_questions(self, all_question_ids: List[str]) -> List[str]:
        """Gibt IDs von Fragen zurück, die mindestens einmal falsch beantwortet wurden"""
        incorrect_questions = []
        
        for q_id in all_question_ids:
            if q_id in self.persistent_stats['question_stats']:
                stats = self.persistent_stats['question_stats'][q_id]
                if stats['incorrect'] > 0:
                    incorrect_questions.append(q_id)
        
        return incorrect_questions
    
    def reset_statistics(self, reset_type: str = "session"):
        """Setzt Statistiken zurück"""
        if reset_type == "session":
            # Nur Session-Statistiken zurücksetzen
            self.session_stats = {
                'correct': 0,
                'incorrect': 0,
                'questions_answered': set(),
                'start_time': time.time()
            }
            self.session_start_time = time.time()
        
        elif reset_type == "all":
            # Alle Statistiken zurücksetzen
            self.persistent_stats = self._create_empty_stats()
            self.session_stats = {
                'correct': 0,
                'incorrect': 0,
                'questions_answered': set(),
                'start_time': time.time()
            }
            self.session_start_time = time.time()
            self.save_statistics()
    
    def _format_duration(self, seconds: float) -> str:
        """Formatiert eine Dauer in Sekunden zu einem lesbaren String"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
    
    def get_daily_stats(self, days: int = 7) -> List[Dict[str, Any]]:
        """Gibt die Statistiken der letzten N Tage zurück"""
        daily_stats = []
        
        for i in range(days):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            if date in self.persistent_stats['daily_stats']:
                stats = self.persistent_stats['daily_stats'][date]
                total = stats['correct'] + stats['incorrect']
                accuracy = (stats['correct'] / max(total, 1)) * 100
                
                daily_stats.append({
                    'date': date,
                    'correct': stats['correct'],
                    'incorrect': stats['incorrect'],
                    'total': total,
                    'accuracy': accuracy,
                    'time_spent': stats['time_spent'],
                    'time_formatted': self._format_duration(stats['time_spent'])
                })
            else:
                daily_stats.append({
                    'date': date,
                    'correct': 0,
                    'incorrect': 0,
                    'total': 0,
                    'accuracy': 0,
                    'time_spent': 0,
                    'time_formatted': '0s'
                })
        
        return daily_stats
    
    def get_answer_distribution(self, questions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analysiert die Verteilung der richtigen Antworten über alle Auswahlmöglichkeiten"""
        distribution = {}
        total_questions = 0
        
        for question in questions:
            correct_answers = question.get('correct_answers', [])
            
            # Verschiedene Formate unterstützen
            if isinstance(correct_answers, list):
                for answer in correct_answers:
                    answer_key = str(answer).upper()
                    if answer_key not in distribution:
                        distribution[answer_key] = 0
                    distribution[answer_key] += 1
                    total_questions += 1
            elif isinstance(correct_answers, str):
                answer_key = correct_answers.upper()
                if answer_key not in distribution:
                    distribution[answer_key] = 0
                distribution[answer_key] += 1
                total_questions += 1
        
        # Sortieren nach Buchstaben
        sorted_distribution = {}
        for key in sorted(distribution.keys()):
            count = distribution[key]
            percentage = (count / max(total_questions, 1)) * 100
            sorted_distribution[key] = {
                'count': count,
                'percentage': percentage
            }
        
        return {
            'distribution': sorted_distribution,
            'total_questions': len(questions),
            'total_correct_answers': total_questions,
            'analysis': self._analyze_distribution(sorted_distribution, total_questions)
        }
    
    def _analyze_distribution(self, distribution: Dict[str, Dict[str, float]], total: int) -> Dict[str, Any]:
        """Analysiert die Antwortverteilung und gibt Insights zurück"""
        if not distribution or total == 0:
            return {
                'is_balanced': True,
                'most_common': None,
                'least_common': None,
                'balance_score': 100,
                'recommendations': []
            }
        
        # Häufigste und seltenste Antworten finden
        sorted_by_count = sorted(distribution.items(), key=lambda x: x[1]['count'], reverse=True)
        most_common = sorted_by_count[0]
        least_common = sorted_by_count[-1]
        
        # Balance-Score berechnen (100 = perfekt ausgewogen)
        expected_percentage = 100 / len(distribution)
        variance = sum((item[1]['percentage'] - expected_percentage) ** 2 for item in distribution.items())
        balance_score = max(0, 100 - (variance / expected_percentage))
        
        # Empfehlungen generieren
        recommendations = []
        if balance_score < 70:
            recommendations.append("Die Antworten sind ungleichmäßig verteilt")
            if most_common[1]['percentage'] > 40:
                recommendations.append(f"Antwort '{most_common[0]}' kommt sehr häufig vor ({most_common[1]['percentage']:.1f}%)")
            if least_common[1]['percentage'] < 5:
                recommendations.append(f"Antwort '{least_common[0]}' kommt sehr selten vor ({least_common[1]['percentage']:.1f}%)")
        else:
            recommendations.append("Die Antworten sind gut ausgewogen")
        
        return {
            'is_balanced': balance_score >= 70,
            'most_common': most_common,
            'least_common': least_common,
            'balance_score': balance_score,
            'recommendations': recommendations
        }

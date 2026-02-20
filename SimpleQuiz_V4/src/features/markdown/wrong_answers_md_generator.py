#!/usr/bin/env python3
"""
MD-Generator für falsch beantwortete Fragen
Erstellt automatisch eine Markdown-Datei mit falsch beantworteten Fragen
und einem KI-Prompt für bessere Erklärungen
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any


class WrongAnswersMDGenerator:
    """Generiert eine MD-Datei mit falsch beantworteten Fragen"""
    
    def __init__(self, output_dir="MD Dateien"):
        """
        Initialisiert den MD-Generator
        
        Args:
            output_dir: Verzeichnis für die MD-Datei
        """
        self.output_dir = output_dir
        self.md_filename = "falsch_beantwortete_fragen.md"
        self.md_filepath = os.path.join(output_dir, self.md_filename)
        
        # Sicherstellen, dass das Verzeichnis existiert
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_ai_prompt(self) -> str:
        """Generiert den KI-Prompt für die MD-Datei"""
        prompt = """# 🤖 KI-Aufgabe: Lernhilfe für falsch beantwortete Fragen

## Deine Aufgabe
Du bist ein erfahrener IT-Trainer und sollst mir helfen, die unten aufgelisteten Fragen besser zu verstehen. 
Ich habe diese Fragen falsch beantwortet und benötige deine Unterstützung.

## Was ich von dir brauche
Für jede Frage möchte ich:

1. **Verständliche Erklärung**: Erkläre die richtige Antwort in einfachen Worten
2. **Merksatz/Eselsbrücke**: Erstelle einen einprägsamen Merksatz, der mir hilft, die Antwort zu behalten
3. **Signalwörter**: Markiere wichtige Signalwörter in der Frage, die auf die richtige Antwort hinweisen
4. **Häufige Fehler**: Erkläre, warum die falschen Antworten verlockend sein könnten
5. **Praxisbezug**: Gib ein praktisches Beispiel, wo dieses Wissen relevant ist

## Format deiner Antwort
Bitte strukturiere deine Antwort so:

```
### Frage [Nummer]
**Erklärung:** [Deine Erklärung]
**Merksatz:** [Dein Merksatz]
**Signalwörter:** [Wichtige Wörter in der Frage]
**Häufige Fehler:** [Warum andere Antworten falsch sind]
**Praxisbezug:** [Praktisches Beispiel]
```

---

"""
        return prompt
    
    def format_question_for_md(self, question: Dict[str, Any], question_number: int) -> str:
        """
        Formatiert eine Frage für die MD-Datei
        
        Args:
            question: Fragen-Dictionary
            question_number: Nummer der Frage
            
        Returns:
            Formatierter Markdown-String
        """
        md_content = f"\n## Frage {question_number}\n\n"
        
        # Frage-Text
        question_text = question.get('question_text', 'Keine Frage vorhanden')
        md_content += f"**Frage:** {question_text}\n\n"
        
        # Antwortoptionen
        options = question.get('options', [])
        if options:
            md_content += "**Antwortoptionen:**\n\n"
            for option in options:
                if isinstance(option, dict):
                    option_id = option.get('id', '?')
                    option_text = option.get('text', '')
                    md_content += f"- **{option_id}.** {option_text}\n"
                else:
                    md_content += f"- {option}\n"
            md_content += "\n"
        
        # Richtige Antwort(en)
        correct_answers = question.get('correct_answers', [])
        if isinstance(correct_answers, list):
            correct_str = ", ".join(str(ans) for ans in correct_answers)
        else:
            correct_str = str(correct_answers)
        
        md_content += f"**Richtige Antwort(en):** {correct_str}\n\n"
        
        # Erklärung (falls vorhanden)
        explanation = question.get('explanation', '')
        if explanation:
            md_content += f"**Vorhandene Erklärung:** {explanation}\n\n"
        
        # Merksatz (falls vorhanden)
        merksatz = question.get('merksatz', '')
        if merksatz:
            md_content += f"**Vorhandener Merksatz:** {merksatz}\n\n"
        
        md_content += "---\n"
        
        return md_content
    
    def generate_md_file(self, wrong_questions: List[Dict[str, Any]]) -> bool:
        """
        Generiert die MD-Datei mit falsch beantworteten Fragen
        
        Args:
            wrong_questions: Liste der falsch beantworteten Fragen
            
        Returns:
            True bei Erfolg, False bei Fehler
        """
        try:
            with open(self.md_filepath, 'w', encoding='utf-8') as f:
                # Header
                f.write("# 📚 Falsch beantwortete Fragen - Lernhilfe\n\n")
                f.write(f"**Erstellt am:** {datetime.now().strftime('%d.%m.%Y um %H:%M Uhr')}\n\n")
                f.write(f"**Anzahl der Fragen:** {len(wrong_questions)}\n\n")
                f.write("---\n\n")
                
                # KI-Prompt
                f.write(self.generate_ai_prompt())
                
                # Fragen
                f.write("# 📝 Deine falsch beantworteten Fragen\n\n")
                
                if not wrong_questions:
                    f.write("🎉 **Großartig!** Du hast aktuell keine Fragen falsch beantwortet.\n\n")
                else:
                    for idx, question in enumerate(wrong_questions, 1):
                        f.write(self.format_question_for_md(question, idx))
                
                # Footer
                f.write("\n---\n\n")
                f.write("## 💡 Tipps zum Lernen\n\n")
                f.write("1. Lies dir die Fragen mehrmals durch\n")
                f.write("2. Versuche die Signalwörter zu identifizieren\n")
                f.write("3. Erstelle eigene Merksätze\n")
                f.write("4. Wiederhole die Fragen regelmäßig\n")
                f.write("5. Nutze die KI-Erklärungen als Lernhilfe\n\n")
                
            print(f"MD-Datei erfolgreich erstellt: {self.md_filepath}")
            return True
            
        except Exception as e:
            print(f"Fehler beim Erstellen der MD-Datei: {e}")
            return False
    
    def update_md_file(self, statistics_manager, data_manager) -> bool:
        """
        Aktualisiert die MD-Datei basierend auf den aktuellen Statistiken
        
        Args:
            statistics_manager: StatisticsManager-Instanz
            data_manager: DataManager-Instanz
            
        Returns:
            True bei Erfolg, False bei Fehler
        """
        try:
            # Alle Fragen-IDs abrufen
            all_questions = data_manager.get_all_questions()
            all_question_ids = [str(self._get_question_id(q)) for q in all_questions]
            
            # Falsch beantwortete Fragen-IDs abrufen
            incorrect_ids = statistics_manager.get_incorrectly_answered_questions(all_question_ids)
            
            # Fragen-Objekte für falsch beantwortete IDs sammeln
            wrong_questions = []
            for question in all_questions:
                q_id = str(self._get_question_id(question))
                if q_id in incorrect_ids:
                    wrong_questions.append(question)
            
            # MD-Datei generieren
            return self.generate_md_file(wrong_questions)
            
        except Exception as e:
            print(f"Fehler beim Aktualisieren der MD-Datei: {e}")
            return False
    
    def _get_question_id(self, question: Dict[str, Any]) -> Any:
        """Hilfsfunktion zum Extrahieren der Fragen-ID"""
        return question.get('id', question.get('question_number', 0))
    
    def get_md_filepath(self) -> str:
        """Gibt den vollständigen Pfad zur MD-Datei zurück"""
        return self.md_filepath

"""
Script zur Überprüfung der Explanations in questions.json
Prüft, ob die Erklärungen zu den korrekten Antworten passen
"""
import json
import re

def load_questions(filepath):
    """Lade questions.json"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def check_explanation_consistency(questions):
    """
    Prüft ob Explanations zu den correct_answers passen
    Gibt eine Liste von verdächtigen Fragen zurück
    """
    suspicious = []
    
    for q in questions:
        q_num = q.get('question_number', 'N/A')
        q_id = q.get('id', 'N/A')
        q_text = q.get('question_text', '')[:100]  # Erste 100 Zeichen
        correct = q.get('correct_answers', [])
        explanation = q.get('explanation', '')
        options = q.get('options', [])
        
        if not explanation or not correct:
            continue
        
        # Erstelle Mapping von IDs zu Texten
        option_map = {opt['id']: opt['text'] for opt in options}
        correct_texts = [option_map.get(ans, '') for ans in correct]
        
        # Prüfe ob die Explanation Begriffe aus falschen Antworten enthält
        # während sie die korrekten Antworten nicht erwähnt
        
        explanation_lower = explanation.lower()
        
        # Sammle Schlüsselwörter aus allen Optionen
        all_keywords = {}
        for opt in options:
            opt_id = opt['id']
            opt_text = opt['text'].lower()
            # Extrahiere wichtige Begriffe (mehr als 3 Zeichen)
            words = re.findall(r'\b\w{4,}\b', opt_text)
            all_keywords[opt_id] = set(words)
        
        # Zähle Erwähnungen pro Option in der Explanation
        mentions = {opt_id: 0 for opt_id in option_map.keys()}
        for opt_id, keywords in all_keywords.items():
            for keyword in keywords:
                if keyword in explanation_lower:
                    mentions[opt_id] += 1
        
        # Prüfe ob falsche Antworten mehr erwähnt werden als korrekte
        correct_mentions = sum(mentions.get(c, 0) for c in correct)
        incorrect_ids = [opt_id for opt_id in option_map.keys() if opt_id not in correct]
        incorrect_mentions = sum(mentions.get(inc, 0) for inc in incorrect_ids)
        
        # Verdächtig wenn:
        # 1. Korrekte Antwort wird gar nicht erwähnt
        # 2. Falsche Antworten werden deutlich mehr erwähnt
        is_suspicious = False
        reason = []
        
        if correct_mentions == 0 and incorrect_mentions > 0:
            is_suspicious = True
            reason.append("Korrekte Antwort wird nicht erwähnt")
        
        if incorrect_mentions > correct_mentions * 2 and incorrect_mentions > 3:
            is_suspicious = True
            reason.append(f"Falsche Antworten werden häufiger erwähnt ({incorrect_mentions} vs {correct_mentions})")
        
        # Spezielle Prüfung: Suche nach expliziten Erwähnungen von Antwortoptionen
        for opt_id in incorrect_ids:
            opt_text = option_map[opt_id].lower()
            # Prüfe ob die Option direkt im Text steht
            if len(opt_text) > 10 and opt_text in explanation_lower:
                is_suspicious = True
                reason.append(f"Falsche Antwort '{option_map[opt_id]}' wird direkt erwähnt")
                break
        
        if is_suspicious:
            suspicious.append({
                'question_number': q_num,
                'id': q_id,
                'question_text': q_text,
                'correct_answers': correct,
                'correct_texts': correct_texts,
                'reason': ' | '.join(reason),
                'mentions': mentions
            })
    
    return suspicious

def main():
    filepath = r'C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json'
    
    print("Lade questions.json...")
    questions = load_questions(filepath)
    print(f"✓ {len(questions)} Fragen geladen\n")
    
    print("Analysiere Explanations...")
    suspicious = check_explanation_consistency(questions)
    
    print(f"\n{'='*80}")
    print(f"ERGEBNIS: {len(suspicious)} verdächtige Fragen gefunden")
    print(f"{'='*80}\n")
    
    if suspicious:
        for i, item in enumerate(suspicious[:50], 1):  # Zeige erste 50
            print(f"{i}. Frage #{item['question_number']} (ID: {item['id']})")
            print(f"   Korrekte Antwort(en): {', '.join(item['correct_answers'])} - {', '.join(item['correct_texts'][:2])}")
            print(f"   Problem: {item['reason']}")
            print(f"   Frage: {item['question_text']}...")
            print()
        
        if len(suspicious) > 50:
            print(f"... und {len(suspicious) - 50} weitere\n")
        
        # Speichere vollständige Liste
        output_file = r'C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\suspicious_explanations.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(suspicious, f, indent=2, ensure_ascii=False)
        print(f"✓ Vollständige Liste gespeichert in: suspicious_explanations.json")
    else:
        print("✓ Keine verdächtigen Explanations gefunden!")

if __name__ == '__main__':
    main()

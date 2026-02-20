"""
Schritt 1: Identifiziere alle Fragen mit fehlenden Explanations
und erstelle eine Liste zum manuellen Ausfüllen
"""
import json

# Lade Fragen
with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Finde alle Fragen ohne Explanation
missing = []
for q in questions:
    if not q.get('explanation', '').strip():
        missing.append({
            'id': q['id'],
            'question_number': q['question_number'],
            'question_text': q['question_text'],
            'options': q['options'],
            'correct_answers': q['correct_answers'],
            'correct_option_texts': [opt['text'] for opt in q['options'] if opt['id'] in q['correct_answers']]
        })

print(f"Gefunden: {len(missing)} Fragen ohne Explanation\n")
print("="*80)

# Speichere in separate Datei für Übersicht
with open('missing_explanations.json', 'w', encoding='utf-8') as f:
    json.dump(missing, f, indent=2, ensure_ascii=False)

print(f"✅ Liste gespeichert in: missing_explanations.json")
print(f"\nErste 5 Fragen:")
for item in missing[:5]:
    print(f"\n{'='*80}")
    print(f"Frage {item['id']}: {item['question_text'][:100]}...")
    print(f"Richtige Antwort(en): {item['correct_answers']} - {item['correct_option_texts']}")

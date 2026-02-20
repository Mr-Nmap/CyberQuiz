"""
Identifiziert alle Fragen mit falschen Explanations und erstellt detaillierte Liste
"""
import json

with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

wrong_explanations = []

for q in questions:
    qid = q['id']
    explanation = q.get('explanation', '').strip()
    correct_answers = q.get('correct_answers', [])
    options = q.get('options', [])
    
    if not explanation or len(explanation) < 50:
        continue
    
    # Hole richtige Antwort-Texte
    correct_texts = []
    for opt in options:
        if opt['id'] in correct_answers:
            correct_texts.append(opt['text'])
    
    # Prüfe ob Explanation mit richtigen Antworten übereinstimmt
    explanation_lower = explanation.lower()
    
    # Suche nach Schlüsselwörtern aus den richtigen Antworten
    found_match = False
    for correct_text in correct_texts:
        words = correct_text.lower().split()[:5]
        for word in words:
            if len(word) > 4 and word in explanation_lower:
                found_match = True
                break
        if found_match:
            break
    
    if not found_match and len(correct_texts) > 0:
        wrong_explanations.append({
            'id': qid,
            'question_number': q['question_number'],
            'question_text': q['question_text'][:150],
            'correct_answers': correct_answers,
            'correct_texts': correct_texts,
            'current_explanation': explanation[:200],
            'all_options': [{'id': opt['id'], 'text': opt['text']} for opt in options]
        })

# Speichere in Datei
with open('wrong_explanations.json', 'w', encoding='utf-8') as f:
    json.dump(wrong_explanations, f, indent=2, ensure_ascii=False)

print(f"✅ {len(wrong_explanations)} falsche Explanations identifiziert")
print(f"📝 Details gespeichert in: wrong_explanations.json")
print(f"\nErste 10 Beispiele:")
for item in wrong_explanations[:10]:
    print(f"\n{'='*80}")
    print(f"Frage {item['id']} (#{item['question_number']})")
    print(f"Richtige Antwort: {item['correct_answers']} - {item['correct_texts']}")
    print(f"Aktuelle Explanation: {item['current_explanation']}...")

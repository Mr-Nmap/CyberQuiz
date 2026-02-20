"""
Intelligentere Erkennung: Findet nur WIRKLICH falsche Explanations
Prüft ob die Explanation die FALSCHE Antwort erklärt
"""
import json

with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

truly_wrong = []

for q in questions:
    qid = q['id']
    explanation = q.get('explanation', '').strip().lower()
    correct_answers = q.get('correct_answers', [])
    options = q.get('options', [])
    
    if not explanation or len(explanation) < 50:
        continue
    
    # Hole richtige UND falsche Antwort-Texte
    correct_texts = []
    wrong_texts = []
    
    for opt in options:
        if opt['id'] in correct_answers:
            correct_texts.append(opt['text'].lower())
        else:
            wrong_texts.append(opt['text'].lower())
    
    if not correct_texts:
        continue
    
    # Prüfe ob Explanation eine FALSCHE Antwort erklärt
    explains_wrong_answer = False
    for wrong_text in wrong_texts:
        # Nimm die ersten signifikanten Wörter der falschen Antwort
        words = [w for w in wrong_text.split() if len(w) > 3][:3]
        matches = sum(1 for word in words if word in explanation)
        
        # Wenn viele Wörter der falschen Antwort in Explanation sind
        if matches >= 2 and len(words) >= 2:
            # Prüfe ob richtige Antwort NICHT erklärt wird
            correct_words = [w for w in correct_texts[0].split() if len(w) > 3][:3]
            correct_matches = sum(1 for word in correct_words if word in explanation)
            
            if correct_matches == 0:
                explains_wrong_answer = True
                truly_wrong.append({
                    'id': qid,
                    'question_number': q['question_number'],
                    'correct_answer': correct_answers[0],
                    'correct_text': correct_texts[0],
                    'wrong_answer_explained': wrong_text,
                    'explanation_preview': explanation[:150]
                })
                break

print(f"🔍 Gefunden: {len(truly_wrong)} WIRKLICH falsche Explanations")
print(f"(Explanations die eine falsche Antwort erklären)\n")

with open('truly_wrong_explanations.json', 'w', encoding='utf-8') as f:
    json.dump(truly_wrong, f, indent=2, ensure_ascii=False)

for item in truly_wrong[:20]:
    print(f"\nFrage {item['id']} (#{item['question_number']})")
    print(f"  Richtige Antwort: {item['correct_answer']} - {item['correct_text']}")
    print(f"  Erklärt aber: {item['wrong_answer_explained']}")
    print(f"  Explanation: {item['explanation_preview']}...")

if len(truly_wrong) > 20:
    print(f"\n... und {len(truly_wrong) - 20} weitere")

print(f"\n✅ Liste gespeichert in: truly_wrong_explanations.json")

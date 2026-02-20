"""
Analysiert questions.json auf fehlende und fehlerhafte Explanations
"""
import json

# Lade Fragen
with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

print(f"Gesamt: {len(questions)} Fragen\n")

# Analysiere Explanations
missing_explanation = []
empty_explanation = []
short_explanation = []  # < 50 Zeichen

for q in questions:
    qid = q['id']
    explanation = q.get('explanation', '').strip()
    
    if not explanation:
        empty_explanation.append(qid)
    elif len(explanation) < 50:
        short_explanation.append((qid, len(explanation), explanation[:50]))

print(f"❌ Komplett fehlende Explanations: {len(empty_explanation)}")
if empty_explanation:
    print(f"   IDs: {empty_explanation[:30]}")
    if len(empty_explanation) > 30:
        print(f"   ... und {len(empty_explanation) - 30} weitere")

print(f"\n⚠️  Sehr kurze Explanations (< 50 Zeichen): {len(short_explanation)}")
if short_explanation:
    for qid, length, text in short_explanation[:10]:
        print(f"   Frage {qid} ({length} Zeichen): {text}")
    if len(short_explanation) > 10:
        print(f"   ... und {len(short_explanation) - 10} weitere")

# Prüfe ob Explanation mit richtigen Antworten übereinstimmt
print("\n\n🔍 Prüfe Übereinstimmung zwischen Explanation und richtigen Antworten...\n")

potentially_wrong = []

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
            correct_texts.append(opt['text'].lower())
    
    # Prüfe ob mindestens ein Teil der richtigen Antwort in Explanation vorkommt
    explanation_lower = explanation.lower()
    
    # Suche nach Schlüsselwörtern aus den richtigen Antworten
    found_match = False
    for correct_text in correct_texts:
        # Nimm die ersten 3-5 Wörter der richtigen Antwort
        words = correct_text.split()[:5]
        for word in words:
            if len(word) > 4 and word in explanation_lower:
                found_match = True
                break
        if found_match:
            break
    
    if not found_match and len(correct_texts) > 0:
        potentially_wrong.append({
            'id': qid,
            'correct_answers': correct_answers,
            'correct_texts': correct_texts,
            'explanation_preview': explanation[:100]
        })

print(f"⚠️  Potentiell falsche Explanations: {len(potentially_wrong)}")
if potentially_wrong:
    for item in potentially_wrong[:15]:
        print(f"\n   Frage {item['id']}:")
        print(f"   Richtige Antwort(en): {item['correct_answers']} - {item['correct_texts']}")
        print(f"   Explanation: {item['explanation_preview']}...")
    if len(potentially_wrong) > 15:
        print(f"\n   ... und {len(potentially_wrong) - 15} weitere")

# Zusammenfassung
print("\n\n" + "="*60)
print("ZUSAMMENFASSUNG")
print("="*60)
print(f"Gesamt Fragen: {len(questions)}")
print(f"Fehlende Explanations: {len(empty_explanation)}")
print(f"Sehr kurze Explanations: {len(short_explanation)}")
print(f"Potentiell falsche Explanations: {len(potentially_wrong)}")
print(f"\nGesamt problematisch: {len(empty_explanation) + len(short_explanation) + len(potentially_wrong)}")

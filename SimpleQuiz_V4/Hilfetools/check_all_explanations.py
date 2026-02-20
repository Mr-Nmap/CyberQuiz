"""
Überprüft alle Explanations auf Plausibilität
Sucht nach Explanations die nicht zur Frage passen
"""
import json
import re

questions_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"

with open(questions_path, 'r', encoding='utf-8') as f:
    questions = json.load(f)

print("🔍 Überprüfe alle Explanations auf Plausibilität...")
print("=" * 80)

suspicious = []

# Bekannte Schlüsselwörter die auf falsche Explanations hindeuten könnten
osint_keywords = ['OSINT', 'open-source intelligence', 'publicly available information']
risk_keywords = ['risk assessment', 'risk analysis']

for q in questions:
    q_num = q.get('question_number')
    q_text = q.get('question_text', '').lower()
    explanation = q.get('explanation', '')
    correct_answers = q.get('correct_answers', [])
    
    # Hole Text der korrekten Antworten
    correct_option_texts = []
    options = q.get('options', [])
    if options and isinstance(options, list):
        for opt in options:
            if isinstance(opt, dict) and opt.get('id') in correct_answers:
                correct_option_texts.append(opt.get('text', '').lower())
    
    # Prüfe auf OSINT in Explanation wenn Frage nicht über OSINT ist
    if any(keyword.lower() in explanation.lower() for keyword in osint_keywords):
        if 'osint' not in q_text and not any('osint' in opt for opt in correct_option_texts):
            suspicious.append({
                'question_number': q_num,
                'reason': 'Explanation mentions OSINT but question does not',
                'question': q_text[:100],
                'explanation_snippet': explanation[:150]
            })
    
    # Prüfe auf sehr kurze Explanations (< 50 Zeichen)
    if len(explanation) < 50 and explanation:
        suspicious.append({
            'question_number': q_num,
            'reason': 'Explanation too short (< 50 chars)',
            'question': q_text[:100],
            'explanation_snippet': explanation
        })
    
    # Prüfe auf leere Explanations
    if not explanation or explanation.strip() == '':
        suspicious.append({
            'question_number': q_num,
            'reason': 'Empty explanation',
            'question': q_text[:100],
            'explanation_snippet': '(leer)'
        })
    
    # Prüfe ob Explanation die richtige Antwort erwähnt
    # (Heuristik: Explanation sollte mindestens ein Wort aus der richtigen Antwort enthalten)
    if correct_option_texts and explanation:
        # Extrahiere wichtige Wörter aus korrekten Antworten (> 3 Zeichen)
        important_words = set()
        for opt_text in correct_option_texts:
            words = re.findall(r'\b\w{4,}\b', opt_text.lower())
            important_words.update(words)
        
        # Prüfe ob mindestens ein wichtiges Wort in Explanation vorkommt
        explanation_lower = explanation.lower()
        if important_words and not any(word in explanation_lower for word in important_words):
            # Nur als verdächtig markieren wenn Explanation lang genug ist
            if len(explanation) > 100:
                suspicious.append({
                    'question_number': q_num,
                    'reason': 'Explanation does not mention correct answer keywords',
                    'question': q_text[:100],
                    'correct_answer': ', '.join(correct_option_texts)[:100],
                    'explanation_snippet': explanation[:150]
                })

print(f"\n📊 ERGEBNIS: {len(suspicious)} verdächtige Explanations gefunden\n")

if suspicious:
    print("⚠️  VERDÄCHTIGE EXPLANATIONS:")
    print("=" * 80)
    
    for i, item in enumerate(suspicious, 1):
        print(f"\n{i}. Frage {item['question_number']}")
        print(f"   Grund: {item['reason']}")
        print(f"   Frage: {item['question'][:80]}...")
        if 'correct_answer' in item:
            print(f"   Richtige Antwort: {item['correct_answer']}")
        print(f"   Explanation: {item['explanation_snippet'][:100]}...")
        print("-" * 80)
    
    # Speichere verdächtige Fragen
    output_file = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\Tools\suspicious_explanations.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(suspicious, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Verdächtige Explanations gespeichert: suspicious_explanations.json")
else:
    print("✅ Keine verdächtigen Explanations gefunden!")

print("\n✨ Fertig!")

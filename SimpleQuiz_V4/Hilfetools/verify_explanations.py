"""
Überprüft ob die 9 korrigierten Explanations noch vorhanden sind
"""
import json

# Die 9 IDs die wir heute korrigiert haben
corrected_ids = [226, 282, 293, 532, 557, 563, 566, 592, 630]

questions_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"

print("🔍 Überprüfe ob korrigierte Explanations vorhanden sind...\n")

with open(questions_path, 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Erstelle ID-Mapping
q_map = {q['id']: q for q in questions}

print("=" * 80)

missing_explanations = []
found_explanations = []

for q_id in corrected_ids:
    if q_id not in q_map:
        print(f"❌ Frage ID {q_id}: NICHT GEFUNDEN")
        missing_explanations.append(q_id)
        continue
    
    question = q_map[q_id]
    explanation = question.get('explanation', '')
    
    if not explanation or len(explanation) < 50:
        print(f"⚠️  Frage {question.get('question_number')} (ID {q_id}): EXPLANATION FEHLT ODER ZU KURZ")
        print(f"   Explanation: {explanation[:100]}")
        missing_explanations.append(q_id)
    else:
        print(f"✅ Frage {question.get('question_number')} (ID {q_id}): Explanation vorhanden ({len(explanation)} Zeichen)")
        print(f"   Erste 80 Zeichen: {explanation[:80]}...")
        found_explanations.append(q_id)
    print()

print("=" * 80)
print(f"\n📊 ERGEBNIS:")
print(f"   ✅ Explanations vorhanden: {len(found_explanations)}/9")
print(f"   ❌ Explanations fehlen: {len(missing_explanations)}/9")

if missing_explanations:
    print(f"\n⚠️  WARNUNG: Folgende IDs haben fehlende/unvollständige Explanations:")
    print(f"   {missing_explanations}")
    print(f"\n💡 Diese müssen erneut generiert werden!")
else:
    print(f"\n✅ ALLE 9 EXPLANATIONS SIND VORHANDEN!")

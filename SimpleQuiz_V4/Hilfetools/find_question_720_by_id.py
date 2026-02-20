"""
Findet Frage mit ID 720 oder question_number 720
"""
import json

json_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"

with open(json_path, 'r', encoding='utf-8') as f:
    questions = json.load(f)

print(f"📂 Durchsuche questions.json ({len(questions)} Fragen)...\n")

# Suche nach ID 720
for question in questions:
    if question.get('id') == 720:
        print(f"✅ Frage mit ID 720 gefunden!")
        print(f"   Question Number: {question.get('question_number')}")
        print(f"   Frage: {question.get('question_text')}\n")
        print(f"   Optionen:")
        for opt in question.get('options', []):
            if isinstance(opt, dict):
                opt_text = opt.get('text')
                opt_id = opt.get('id')
                is_correct = opt_id in question.get('correct_answers', [])
                marker = "✅" if is_correct else "❌"
                print(f"      {marker} {opt_id}: {opt_text}")
        print(f"\n   Richtige Antwort(en): {question.get('correct_answers')}")
        
        # Prüfe speziell SCAP
        for opt in question.get('options', []):
            if isinstance(opt, dict) and opt.get('text') == 'SCAP':
                is_correct = opt.get('id') in question.get('correct_answers', [])
                print(f"\n   🔍 SCAP ist: {'✅ RICHTIG' if is_correct else '❌ FALSCH'}")
        break
else:
    print("❌ Frage mit ID 720 nicht gefunden")

# Zeige auch die Fragen um ID 720 herum
print(f"\n📋 Fragen um ID 720 herum:")
for question in questions:
    q_id = question.get('id')
    if 718 <= q_id <= 722:
        print(f"   ID {q_id}, Q#{question.get('question_number')}: {question.get('question_text')[:50]}...")

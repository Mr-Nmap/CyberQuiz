"""
Überprüft alle SCAP-Vorkommen in questions_1.json
"""
import json

json_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"

with open(json_path, 'r', encoding='utf-8') as f:
    questions = json.load(f)

print("🔍 Suche nach SCAP in allen Fragen...\n")

scap_correct = 0
scap_incorrect = 0
scap_questions = []

for question in questions:
    q_id = question.get('id')
    q_number = question.get('question_number')
    q_text = question.get('question_text', '')[:60]
    options = question.get('options', [])
    correct_answers = question.get('correct_answers', [])
    
    for option in options:
        if isinstance(option, dict):
            option_id = option.get('id', '')
            option_text = option.get('text', '').strip()
            
            if option_text == 'SCAP':
                is_correct = option_id in correct_answers
                
                if is_correct:
                    scap_correct += 1
                    status = "✅ RICHTIG"
                else:
                    scap_incorrect += 1
                    status = "❌ FALSCH"
                
                scap_questions.append({
                    'id': q_id,
                    'number': q_number,
                    'text': q_text,
                    'option_id': option_id,
                    'is_correct': is_correct,
                    'correct_answers': correct_answers
                })
                
                print(f"{status} - Frage {q_number} (ID {q_id}): {q_text}...")
                print(f"         Option {option_id}: SCAP")
                print(f"         Richtige Antworten: {correct_answers}\n")

print(f"\n📊 SCAP Statistik:")
print(f"   - Als richtig: {scap_correct}")
print(f"   - Als falsch: {scap_incorrect}")
print(f"   - Gesamt: {scap_correct + scap_incorrect}")

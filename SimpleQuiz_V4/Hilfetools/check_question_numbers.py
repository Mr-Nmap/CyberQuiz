"""
Zeigt Question Number Bereiche in allen JSON-Dateien
"""
import json
import os

data_dir = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data"

json_files = ['questions.json', 'questions_1.json', 'questions_2.json']

for filename in json_files:
    filepath = os.path.join(data_dir, filename)
    
    if not os.path.exists(filepath):
        continue
    
    with open(filepath, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    
    q_numbers = [int(q.get('question_number')) if q.get('question_number') else 0 for q in questions]
    q_numbers_sorted = sorted(q_numbers)
    
    print(f"📂 {filename}:")
    print(f"   Anzahl Fragen: {len(questions)}")
    print(f"   Question Numbers: {min(q_numbers_sorted)} bis {max(q_numbers_sorted)}")
    print(f"   Letzte 10 Question Numbers: {q_numbers_sorted[-10:]}")
    
    # Prüfe ob 720 in der Nähe ist
    nearby = [n for n in q_numbers_sorted if 715 <= n <= 725]
    if nearby:
        print(f"   Question Numbers 715-725: {nearby}")
    
    print()

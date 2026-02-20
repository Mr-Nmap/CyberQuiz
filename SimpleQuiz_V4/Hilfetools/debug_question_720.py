"""
Debug Frage 720 komplett
"""
import json

json_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"

with open(json_path, 'r', encoding='utf-8') as f:
    questions = json.load(f)

for question in questions:
    if question.get('id') == 720:
        print("📋 KOMPLETTE FRAGE 720:\n")
        print(json.dumps(question, indent=2, ensure_ascii=False))
        break

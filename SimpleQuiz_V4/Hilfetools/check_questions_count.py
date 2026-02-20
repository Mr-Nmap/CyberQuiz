import json

data = json.load(open(r'C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions_1.json', 'r', encoding='utf-8'))
print(f'Anzahl Fragen: {len(data)}')
print(f'Erste ID: {data[0]["id"]}')
print(f'Letzte ID: {data[-1]["id"]}')
print(f'Letzte Question Number: {data[-1]["question_number"]}')

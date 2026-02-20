import json

q = json.load(open('data/questions.json', encoding='utf-8'))
target = [x for x in q if x.get('question_number') == 205]

if target:
    print('Frage 205:')
    print('ID:', target[0]['id'])
    print('Frage:', target[0]['question_text'][:200])
    print('\nOptionen:')
    for opt in target[0]['options']:
        print(f"  {opt['id']}: {opt['text']}")
    print('\nKorrekte Antwort(en):', target[0]['correct_answers'])
    print('\nAktuelle Explanation:')
    print(target[0]['explanation'])
else:
    print('Frage 205 nicht gefunden')

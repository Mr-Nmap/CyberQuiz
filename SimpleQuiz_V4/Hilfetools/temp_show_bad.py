import json

data = json.load(open('data/questions.json', 'r', encoding='utf-8'))

bad_patterns = [
    'directly addresses the security requirement',
    'ensures organizational compliance',
    'addresses known vulnerabilities by applying',
    'addresses the human element',
    'provides enhanced security by requiring',
    'enables security teams to detect, analyze',
    'ensures business continuity by providing the ability to restore',
]

bad_ids = set()
for q in data:
    exp = q.get('explanation', '')
    if any(p in exp for p in bad_patterns):
        bad_ids.add(q['id'])
    else:
        # Check "X is the correct answer. X directly/..." short generic
        ca_texts = [o['text'] for o in q.get('options', []) if o['id'] in q.get('correct_answers', [])]
        for ca in ca_texts:
            if exp.startswith(ca + ' is the correct answer.') and len(exp) < 200:
                bad_ids.add(q['id'])

bad_qs = [q for q in data if q['id'] in bad_ids]
bad_qs.sort(key=lambda x: x['id'])

with open('temp_bad_questions.txt', 'w', encoding='utf-8') as f:
    for q in bad_qs:
        opts = {o['id']: o['text'] for o in q['options']}
        ca = q['correct_answers']
        ca_text = ', '.join([f"{c}: {opts.get(c,'')}" for c in ca])
        all_opts = ' | '.join([f"{o['id']}: {o['text']}" for o in q['options']])
        f.write(f"ID={q['id']}\n")
        f.write(f"Q: {q['question_text']}\n")
        f.write(f"OPTIONS: {all_opts}\n")
        f.write(f"CORRECT: {ca_text}\n")
        f.write(f"OLD_EXP: {q['explanation'][:120]}...\n")
        f.write(f"---\n")

print(f"Wrote {len(bad_qs)} bad questions to temp_bad_questions.txt")

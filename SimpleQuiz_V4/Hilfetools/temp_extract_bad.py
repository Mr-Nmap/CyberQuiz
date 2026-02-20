import json

data = json.load(open('data/questions.json', 'r', encoding='utf-8'))

bad_patterns = [
    'directly addresses the security requirement',
    'ensures organizational compliance',
    'addresses known vulnerabilities by applying',
    'addresses the human element',
    'provides enhanced security by requiring',
    'enables security teams to detect, analyze',
]

bad = []
for q in data:
    exp = q.get('explanation', '')
    if any(p in exp for p in bad_patterns):
        bad.append(q)

# Also check for "X is the correct answer. X ..." pattern where explanation is just restating
for q in data:
    if q in bad:
        continue
    exp = q.get('explanation', '')
    ca_texts = []
    for opt in q.get('options', []):
        if opt['id'] in q.get('correct_answers', []):
            ca_texts.append(opt['text'])
    # Check if explanation starts with answer text + "is the correct answer"
    for ca in ca_texts:
        if exp.startswith(ca + ' is the correct answer'):
            # Check if the rest is generic
            rest = exp[len(ca + ' is the correct answer'):]
            if len(rest) < 150:  # Very short generic explanation
                bad.append(q)
                break

print(f"Total questions: {len(data)}")
print(f"Bad explanations: {len(bad)}")
print()

for q in bad:
    ca = q['correct_answers']
    opts = {o['id']: o['text'] for o in q['options']}
    ca_text = ', '.join([opts.get(c, c) for c in ca])
    print(f"--- ID {q['id']} ---")
    print(f"Q: {q['question_text'][:150]}")
    print(f"A: {ca_text}")
    print(f"EXP: {q['explanation'][:100]}...")
    print()

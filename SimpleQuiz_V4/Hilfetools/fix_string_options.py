"""
Konvertiert String-Optionen in echte Dictionary-Objekte
"""
import json
import re
import shutil
from datetime import datetime

json_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"

# Backup erstellen
backup_path = json_path.replace('.json', f'_backup_before_fix_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
print(f"💾 Erstelle Backup: {backup_path}")
shutil.copy2(json_path, backup_path)

# Lade Daten
with open(json_path, 'r', encoding='utf-8') as f:
    questions = json.load(f)

print(f"📖 Lade {len(questions)} Fragen...")

fixed_count = 0
error_count = 0

for question in questions:
    options = question.get('options', [])
    new_options = []
    
    for opt in options:
        if isinstance(opt, str):
            # String-Option -> muss geparst werden
            try:
                # Versuche mit eval (vorsichtig!)
                opt_dict = eval(opt)
                if isinstance(opt_dict, dict):
                    new_options.append(opt_dict)
                    fixed_count += 1
                else:
                    new_options.append(opt)
                    error_count += 1
            except:
                # Fallback: Regex-Parsing
                id_match = re.search(r"'id':\s*'([A-Z])'", opt)
                text_match = re.search(r"'text':\s*'([^']*)'", opt)
                
                if id_match and text_match:
                    new_options.append({
                        'id': id_match.group(1),
                        'text': text_match.group(1)
                    })
                    fixed_count += 1
                else:
                    new_options.append(opt)
                    error_count += 1
        else:
            # Bereits ein Dict
            new_options.append(opt)
    
    question['options'] = new_options

print(f"\n✅ Konvertierung abgeschlossen:")
print(f"   - String-Optionen konvertiert: {fixed_count}")
print(f"   - Fehler: {error_count}")

# Speichere korrigierte Daten
print(f"\n💾 Speichere korrigierte questions.json...")
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(questions, f, indent=2, ensure_ascii=False)

print(f"✅ Fertig! questions.json wurde korrigiert.")

# Verifiziere Frage 720
print(f"\n🔍 Verifiziere Frage 720...")
for question in questions:
    if question.get('id') == 720:
        print(f"   Frage: {question.get('question_text')}")
        print(f"   Optionen:")
        for opt in question.get('options', []):
            if isinstance(opt, dict):
                opt_id = opt.get('id')
                opt_text = opt.get('text')
                is_correct = opt_id in question.get('correct_answers', [])
                marker = "✅" if is_correct else "❌"
                print(f"      {marker} {opt_id}: {opt_text}")
        break

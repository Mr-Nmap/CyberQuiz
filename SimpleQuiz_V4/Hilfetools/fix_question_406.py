"""
Korrigiert die Explanation für Frage 406
"""
import json
import shutil
from datetime import datetime

questions_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"

# Backup erstellen
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = questions_path.replace('.json', f'_backup_before_fix_q406_{timestamp}.json')
shutil.copy2(questions_path, backup_path)
print(f"💾 Backup erstellt: {backup_path}")

# Lade questions.json
with open(questions_path, 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Finde Frage 406
q406_index = None
for i, q in enumerate(questions):
    if q.get('question_number') == 406:
        q406_index = i
        break

if q406_index is None:
    print("❌ Frage 406 nicht gefunden!")
    exit(1)

# Neue korrekte Explanation
new_explanation = """Developing and providing training on data protection policies is the first and most critical step for ensuring compliance with privacy regulations. Before implementing technical controls (like encryption or access controls), employees must understand:

1. What constitutes sensitive data
2. Legal requirements (GDPR, CCPA, HIPAA, etc.)
3. Proper handling procedures
4. Their responsibilities and obligations
5. Consequences of non-compliance

Training creates a foundation of awareness and establishes a culture of privacy compliance. Without proper training, even the best technical controls can fail due to human error or lack of understanding. Organizations must ensure all personnel who handle sensitive data understand privacy regulations and their role in compliance before implementing other security measures.

While access controls (A), incident response plans (C), and security software (D) are all important, they are secondary to establishing a knowledgeable workforce that understands why these measures exist and how to use them properly."""

# Alte Explanation speichern für Vergleich
old_explanation = questions[q406_index]['explanation']

# Aktualisiere Explanation
questions[q406_index]['explanation'] = new_explanation

# Speichere aktualisierte questions.json
with open(questions_path, 'w', encoding='utf-8') as f:
    json.dump(questions, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("✅ Frage 406 - Explanation erfolgreich korrigiert!")
print("=" * 80)

print("\n📝 ALTE (FALSCHE) EXPLANATION:")
print("-" * 80)
print(old_explanation[:200] + "...")
print("-" * 80)

print("\n✅ NEUE (KORREKTE) EXPLANATION:")
print("-" * 80)
print(new_explanation)
print("-" * 80)

print(f"\n💾 Backup: {backup_path}")
print("✨ Fertig!")

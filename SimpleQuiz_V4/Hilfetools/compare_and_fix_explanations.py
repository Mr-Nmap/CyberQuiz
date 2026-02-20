"""
Vergleicht aktuelle questions.json mit Backup
Findet geänderte correct_answers und passt Explanations an
"""
import json
import shutil
from datetime import datetime

def compare_questions(current_path, backup_path):
    """Vergleicht zwei JSON-Dateien und findet Änderungen"""
    
    print("📖 Lade aktuelle questions.json...")
    with open(current_path, 'r', encoding='utf-8') as f:
        current = json.load(f)
    
    print("📖 Lade Backup...")
    with open(backup_path, 'r', encoding='utf-8') as f:
        backup = json.load(f)
    
    # Erstelle Mapping: ID -> Question
    current_map = {q['id']: q for q in current}
    backup_map = {q['id']: q for q in backup}
    
    changed_questions = []
    
    print("\n🔍 Vergleiche Fragen...\n")
    
    for q_id, current_q in current_map.items():
        if q_id not in backup_map:
            continue
        
        backup_q = backup_map[q_id]
        
        # Vergleiche correct_answers
        current_answers = set(current_q.get('correct_answers', []))
        backup_answers = set(backup_q.get('correct_answers', []))
        
        if current_answers != backup_answers:
            changed_questions.append({
                'id': q_id,
                'question_number': current_q.get('question_number'),
                'question_text': current_q.get('question_text', '')[:80],
                'old_answers': sorted(list(backup_answers)),
                'new_answers': sorted(list(current_answers)),
                'options': current_q.get('options', []),
                'current_explanation': current_q.get('explanation', '')
            })
            
            print(f"✏️  Frage {current_q.get('question_number')} (ID {q_id}):")
            print(f"   {current_q.get('question_text', '')[:60]}...")
            print(f"   ALT: {sorted(list(backup_answers))} → NEU: {sorted(list(current_answers))}")
            
            # Zeige welche Optionen das sind
            for opt in current_q.get('options', []):
                if isinstance(opt, dict):
                    opt_id = opt.get('id')
                    opt_text = opt.get('text')
                    if opt_id in current_answers:
                        print(f"   ✅ NEU RICHTIG: {opt_id}. {opt_text}")
                    elif opt_id in backup_answers:
                        print(f"   ❌ VORHER RICHTIG: {opt_id}. {opt_text}")
            print()
    
    return changed_questions

def generate_new_explanation(question_data):
    """Generiert neue Explanation basierend auf der richtigen Antwort"""
    
    q_text = question_data['question_text']
    new_answers = question_data['new_answers']
    options = question_data['options']
    
    # Finde die richtigen Optionen
    correct_options = []
    for opt in options:
        if isinstance(opt, dict) and opt.get('id') in new_answers:
            correct_options.append(opt.get('text'))
    
    # Erstelle Prompt für Explanation
    prompt = f"""Frage: {q_text}

Richtige Antwort(en): {', '.join(new_answers)} - {', '.join(correct_options)}

Bitte generiere eine präzise Erklärung nach CompTIA Security+ SY0-701 Standard, die erklärt warum diese Antwort richtig ist."""
    
    return prompt

if __name__ == "__main__":
    current_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
    backup_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions_backup_before_fix_20260207_123255.json"
    
    print("🔄 Starte Vergleich...\n")
    
    changed = compare_questions(current_path, backup_path)
    
    print(f"\n📊 ZUSAMMENFASSUNG:")
    print(f"   Geänderte Fragen: {len(changed)}")
    
    if changed:
        print(f"\n📝 Fragen die neue Explanations benötigen:")
        for q in changed:
            print(f"\n{'='*80}")
            print(f"Frage {q['question_number']} (ID {q['id']})")
            print(f"Text: {q['question_text']}")
            print(f"Alte Antwort: {q['old_answers']}")
            print(f"Neue Antwort: {q['new_answers']}")
            print(f"\nOptionen:")
            for opt in q['options']:
                if isinstance(opt, dict):
                    marker = "✅" if opt.get('id') in q['new_answers'] else "  "
                    print(f"  {marker} {opt.get('id')}. {opt.get('text')}")
            print(f"\nAktuelle Explanation:")
            print(f"{q['current_explanation'][:200]}...")
            print(f"\n{'='*80}")
        
        # Speichere Liste für weitere Verarbeitung
        output_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\Tools\changed_questions.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(changed, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Liste gespeichert: {output_path}")
    else:
        print("\n✅ Keine Änderungen gefunden!")

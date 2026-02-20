"""
Vergleicht questions_1.json und questions_2.json
Fügt neue Fragen aus questions_2 in questions_1 ein
"""
import json
import shutil
from datetime import datetime

def load_json(file_path):
    """Lädt JSON-Datei"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, file_path):
    """Speichert JSON-Datei"""
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def merge_questions(questions_1_path, questions_2_path, output_path):
    """Merged neue Fragen aus questions_2 in questions_1"""
    
    print("📖 Lade questions_1.json...")
    questions_1 = load_json(questions_1_path)
    
    print("📖 Lade questions_2.json...")
    questions_2 = load_json(questions_2_path)
    
    # Erstelle Backup
    backup_path = questions_1_path.replace('.json', f'_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
    print(f"💾 Erstelle Backup: {backup_path}")
    shutil.copy2(questions_1_path, backup_path)
    
    # Sammle IDs aus questions_1
    existing_ids = set()
    existing_question_numbers = set()
    
    for q in questions_1:
        existing_ids.add(q.get('id'))
        existing_question_numbers.add(q.get('question_number'))
    
    print(f"\n📊 Statistik questions_1:")
    print(f"   - Anzahl Fragen: {len(questions_1)}")
    print(f"   - IDs: {min(existing_ids)} bis {max(existing_ids)}")
    print(f"   - Question Numbers: {min(existing_question_numbers)} bis {max(existing_question_numbers)}")
    
    # Sammle IDs aus questions_2
    q2_ids = set()
    q2_question_numbers = set()
    
    for q in questions_2:
        q2_ids.add(q.get('id'))
        q2_question_numbers.add(q.get('question_number'))
    
    print(f"\n📊 Statistik questions_2:")
    print(f"   - Anzahl Fragen: {len(questions_2)}")
    print(f"   - IDs: {min(q2_ids)} bis {max(q2_ids)}")
    print(f"   - Question Numbers: {min(q2_question_numbers)} bis {max(q2_question_numbers)}")
    
    # Finde neue Fragen (die nicht in questions_1 sind)
    new_questions = []
    duplicate_ids = []
    duplicate_question_numbers = []
    
    for q in questions_2:
        q_id = q.get('id')
        q_number = q.get('question_number')
        
        # Prüfe ob ID bereits existiert
        if q_id in existing_ids:
            duplicate_ids.append(q_id)
            continue
        
        # Prüfe ob Question Number bereits existiert
        if q_number in existing_question_numbers:
            duplicate_question_numbers.append(q_number)
            # Trotzdem hinzufügen, aber mit neuer ID
            # Finde nächste freie ID
            next_id = max(existing_ids) + 1
            while next_id in existing_ids:
                next_id += 1
            
            q['id'] = next_id
            existing_ids.add(next_id)
            print(f"⚠️  Question #{q_number} existiert bereits, verwende neue ID: {next_id}")
        
        new_questions.append(q)
        existing_ids.add(q.get('id'))
        existing_question_numbers.add(q.get('question_number'))
    
    print(f"\n🔍 Analyse:")
    print(f"   - Neue Fragen gefunden: {len(new_questions)}")
    print(f"   - Duplikate (ID): {len(duplicate_ids)}")
    if duplicate_ids:
        print(f"     IDs: {sorted(duplicate_ids)[:10]}{'...' if len(duplicate_ids) > 10 else ''}")
    print(f"   - Duplikate (Question Number): {len(duplicate_question_numbers)}")
    if duplicate_question_numbers:
        print(f"     Numbers: {sorted(duplicate_question_numbers)[:10]}{'...' if len(duplicate_question_numbers) > 10 else ''}")
    
    if not new_questions:
        print("\n✅ Keine neuen Fragen zum Hinzufügen gefunden!")
        return
    
    # Merge: Füge neue Fragen hinzu
    merged_questions = questions_1 + new_questions
    
    # Sortiere nach ID
    merged_questions.sort(key=lambda x: x.get('id', 0))
    
    print(f"\n💾 Speichere merged questions...")
    save_json(merged_questions, output_path)
    
    print(f"\n✅ Merge abgeschlossen!")
    print(f"   - Vorher: {len(questions_1)} Fragen")
    print(f"   - Neue Fragen: {len(new_questions)}")
    print(f"   - Nachher: {len(merged_questions)} Fragen")
    print(f"   - Gespeichert in: {output_path}")
    
    # Zeige Beispiele der neuen Fragen
    if new_questions:
        print(f"\n📝 Beispiele neuer Fragen:")
        for i, q in enumerate(new_questions[:5], 1):
            print(f"   {i}. ID {q.get('id')}, Q#{q.get('question_number')}: {q.get('question_text', '')[:60]}...")

if __name__ == "__main__":
    questions_1_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions_1.json"
    questions_2_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions_2.json"
    output_path = questions_1_path  # Überschreibe questions_1.json
    
    print("🔄 Starte Merge-Prozess...\n")
    merge_questions(questions_1_path, questions_2_path, output_path)
    print("\n✨ Fertig!")

"""
Überprüft alle Backup-Dateien und zeigt Fragenanzahl
"""
import json
import os
from datetime import datetime

data_dir = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data"

files_to_check = [
    "questions.json",
    "questions_1.json",
    "questions_backup_before_explanation_update_20260208_120451.json",
    "questions_backup_before_fix_20260207_123255.json",
    "questions_1_backup_20260207_122547.json",
    "questions_backup_old.json"
]

print("📊 ÜBERPRÜFUNG ALLER FRAGEN-DATEIEN\n")
print("=" * 80)

results = []

for filename in files_to_check:
    filepath = os.path.join(data_dir, filename)
    
    if not os.path.exists(filepath):
        print(f"❌ {filename}: NICHT GEFUNDEN")
        continue
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        count = len(data)
        file_size = os.path.getsize(filepath)
        mod_time = datetime.fromtimestamp(os.path.getmtime(filepath))
        
        results.append({
            'name': filename,
            'count': count,
            'size': file_size,
            'modified': mod_time
        })
        
        print(f"\n📁 {filename}")
        print(f"   Fragen: {count}")
        print(f"   Größe: {file_size:,} bytes")
        print(f"   Geändert: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Zeige erste und letzte Frage-ID
        if data:
            first_q = data[0].get('question_number', data[0].get('id', '?'))
            last_q = data[-1].get('question_number', data[-1].get('id', '?'))
            print(f"   Fragen-Range: {first_q} bis {last_q}")
        
    except Exception as e:
        print(f"❌ {filename}: FEHLER - {e}")

print("\n" + "=" * 80)
print("\n📊 ZUSAMMENFASSUNG:")

# Sortiere nach Anzahl
results.sort(key=lambda x: x['count'], reverse=True)

for r in results:
    marker = "✅" if r['count'] == 735 else ("⚠️" if r['count'] > 700 else "❌")
    print(f"{marker} {r['name']}: {r['count']} Fragen")

print("\n💡 EMPFEHLUNG:")
max_count = max(r['count'] for r in results)
best_file = [r for r in results if r['count'] == max_count][0]
print(f"   Die Datei mit den meisten Fragen ({max_count}) ist:")
print(f"   📄 {best_file['name']}")
print(f"   📅 Zuletzt geändert: {best_file['modified'].strftime('%Y-%m-%d %H:%M:%S')}")

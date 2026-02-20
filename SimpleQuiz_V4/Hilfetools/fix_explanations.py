"""
Korrigiert alle nichtssagenden Explanations in questions.json.
Lädt Fixes aus fix_data_*.py Dateien.
"""
import json, shutil, importlib, glob
from datetime import datetime

src = 'data/questions.json'
backup = f'data/questions_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
shutil.copy2(src, backup)
print(f"Backup: {backup}")

with open(src, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Sammle alle Fixes aus fix_data_*.py Dateien
all_fixes = {}
for mod_file in sorted(glob.glob('fix_data_*.py')):
    mod_name = mod_file.replace('.py', '')
    mod = importlib.import_module(mod_name)
    all_fixes.update(mod.fixes)
    print(f"  Loaded {len(mod.fixes)} fixes from {mod_file}")

print(f"\nTotal fixes: {len(all_fixes)}")

count = 0
for q in data:
    if q['id'] in all_fixes:
        q['explanation'] = all_fixes[q['id']]
        count += 1

with open(src, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Updated {count} explanations in {src}")

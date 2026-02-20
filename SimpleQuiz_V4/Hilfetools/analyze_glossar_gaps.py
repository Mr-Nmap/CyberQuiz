"""
Analysiert welche Security+ Begriffe aus questions.json im Glossar fehlen
"""
import json
import re

# Lade Fragen
with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Lade Glossar
with open('data/Security+ Glossar.md', 'r', encoding='utf-8') as f:
    glossar_content = f.read().lower()

# Extrahiere alle technischen Begriffe und Akronyme aus Fragen
terms_from_questions = set()

for q in questions:
    # Aus Frage-Text
    text = q['question_text'] + ' '
    # Aus Antwort-Optionen
    for opt in q.get('options', []):
        text += opt['text'] + ' '
    # Aus Explanation
    text += q.get('explanation', '')
    
    # Finde Akronyme (2-6 Großbuchstaben)
    acronyms = re.findall(r'\b[A-Z]{2,6}\b', text)
    terms_from_questions.update(acronyms)
    
    # Finde wichtige Begriffe (beginnen mit Großbuchstaben, min 4 Zeichen)
    important_words = re.findall(r'\b[A-Z][a-z]{3,}\b', text)
    terms_from_questions.update(important_words)

# Prüfe welche Begriffe im Glossar fehlen
missing_terms = []
for term in sorted(terms_from_questions):
    term_lower = term.lower()
    # Prüfe ob Begriff im Glossar vorkommt
    if term_lower not in glossar_content:
        missing_terms.append(term)

# Filtere häufige nicht-technische Wörter
common_words = {'Which', 'Following', 'Best', 'Most', 'Company', 'Security', 'System', 
                'Network', 'User', 'Data', 'Administrator', 'Server', 'Application',
                'Organization', 'Employee', 'Information', 'Access', 'Attack', 'Policy',
                'Management', 'Control', 'Device', 'Service', 'Process', 'File', 'Email',
                'Website', 'Internet', 'Computer', 'Software', 'Hardware', 'Database',
                'Password', 'Account', 'Authentication', 'Encryption', 'Firewall'}

technical_missing = [t for t in missing_terms if t not in common_words]

print(f"📊 Analyse-Ergebnis:")
print(f"Gesamt extrahierte Begriffe: {len(terms_from_questions)}")
print(f"Fehlende Begriffe (roh): {len(missing_terms)}")
print(f"Technische fehlende Begriffe: {len(technical_missing)}\n")

# Gruppiere nach Kategorie (Akronyme vs. Begriffe)
acronyms_missing = [t for t in technical_missing if t.isupper() and len(t) <= 6]
concepts_missing = [t for t in technical_missing if not t.isupper()]

print(f"Fehlende Akronyme ({len(acronyms_missing)}):")
for term in sorted(acronyms_missing)[:50]:
    print(f"  - {term}")
if len(acronyms_missing) > 50:
    print(f"  ... und {len(acronyms_missing) - 50} weitere")

print(f"\nFehlende Konzepte ({len(concepts_missing)}):")
for term in sorted(concepts_missing)[:30]:
    print(f"  - {term}")
if len(concepts_missing) > 30:
    print(f"  ... und {len(concepts_missing) - 30} weitere")

# Speichere für weitere Verarbeitung
with open('missing_glossar_terms.json', 'w', encoding='utf-8') as f:
    json.dump({
        'acronyms': sorted(acronyms_missing),
        'concepts': sorted(concepts_missing)
    }, f, indent=2)

print(f"\n✅ Liste gespeichert in: missing_glossar_terms.json")

"""
Analysiert alle Antwortoptionen aus questions.json
Erstellt eine detaillierte Auswertung in Markdown-Format
"""
import json
from collections import defaultdict
from typing import Dict, List, Tuple

def analyze_answer_options(json_path: str) -> Dict:
    """Analysiert alle Antwortoptionen"""
    
    with open(json_path, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    
    # Statistiken sammeln
    option_stats = defaultdict(lambda: {'correct': 0, 'incorrect': 0, 'total': 0})
    
    for question in questions:
        options = question.get('options', [])
        correct_answers = question.get('correct_answers', [])
        
        for option in options:
            if isinstance(option, dict):
                option_id = option.get('id', '')
                option_text = option.get('text', '').strip()
            else:
                continue
            
            if not option_text:
                continue
            
            # Zähle Vorkommen
            option_stats[option_text]['total'] += 1
            
            # Prüfe ob richtig oder falsch
            if option_id in correct_answers:
                option_stats[option_text]['correct'] += 1
            else:
                option_stats[option_text]['incorrect'] += 1
    
    return dict(option_stats)

def generate_markdown_report(stats: Dict, output_path: str):
    """Generiert Markdown-Report"""
    
    # Sortiere nach Häufigkeit (total)
    sorted_by_total = sorted(stats.items(), key=lambda x: x[1]['total'], reverse=True)
    
    # Kategorisiere
    always_correct = []
    always_incorrect = []
    mixed = []
    
    for option_text, counts in sorted_by_total:
        if counts['correct'] > 0 and counts['incorrect'] == 0:
            always_correct.append((option_text, counts))
        elif counts['incorrect'] > 0 and counts['correct'] == 0:
            always_incorrect.append((option_text, counts))
        else:
            mixed.append((option_text, counts))
    
    # Erstelle Markdown
    lines = []
    lines.append("# 📊 Analyse der Antwortoptionen - Security+ Quiz\n")
    lines.append(f"**Gesamt analysierte Optionen:** {len(stats)}\n")
    lines.append(f"**Immer richtige Optionen:** {len(always_correct)}\n")
    lines.append(f"**Immer falsche Optionen:** {len(always_incorrect)}\n")
    lines.append(f"**Gemischte Optionen:** {len(mixed)}\n")
    lines.append("\n---\n\n")
    
    # Tabelle 1: Alle Optionen mit Statistiken
    lines.append("## 📋 Tabelle 1: Alle Antwortoptionen (sortiert nach Häufigkeit)\n\n")
    lines.append("| Antwortoption | Gesamt | Als richtig | Als falsch | Richtig % |\n")
    lines.append("|---------------|--------|-------------|------------|----------|\n")
    
    for option_text, counts in sorted_by_total:
        total = counts['total']
        correct = counts['correct']
        incorrect = counts['incorrect']
        correct_pct = (correct / total * 100) if total > 0 else 0
        
        lines.append(f"| {option_text} | {total} | {correct} | {incorrect} | {correct_pct:.1f}% |\n")
    
    lines.append("\n---\n\n")
    
    # Tabelle 2: Kategorisierung
    lines.append("## 🎯 Tabelle 2: Kategorisierung der Antwortoptionen\n\n")
    lines.append("### ✅ Optionen die IMMER richtig sind\n\n")
    
    if always_correct:
        lines.append("| Antwortoption | Vorkommen |\n")
        lines.append("|---------------|----------|\n")
        for option_text, counts in always_correct:
            lines.append(f"| {option_text} | {counts['total']}x |\n")
    else:
        lines.append("*Keine Optionen gefunden, die immer richtig sind.*\n")
    
    lines.append("\n### ❌ Optionen die IMMER falsch sind\n\n")
    
    if always_incorrect:
        lines.append("| Antwortoption | Vorkommen |\n")
        lines.append("|---------------|----------|\n")
        for option_text, counts in always_incorrect:
            lines.append(f"| {option_text} | {counts['total']}x |\n")
    else:
        lines.append("*Keine Optionen gefunden, die immer falsch sind.*\n")
    
    lines.append("\n---\n\n")
    
    # Tabelle 3: Gemischte Optionen (interessanteste Fälle)
    lines.append("## 🔀 Tabelle 3: Gemischte Optionen (manchmal richtig, manchmal falsch)\n\n")
    
    if mixed:
        lines.append("| Antwortoption | Gesamt | Richtig | Falsch | Richtig % |\n")
        lines.append("|---------------|--------|---------|--------|----------|\n")
        for option_text, counts in mixed:
            total = counts['total']
            correct = counts['correct']
            incorrect = counts['incorrect']
            correct_pct = (correct / total * 100) if total > 0 else 0
            lines.append(f"| {option_text} | {total} | {correct} | {incorrect} | {correct_pct:.1f}% |\n")
    else:
        lines.append("*Keine gemischten Optionen gefunden.*\n")
    
    lines.append("\n---\n\n")
    
    # Top 20 häufigste Optionen
    lines.append("## 🏆 Top 20 häufigste Antwortoptionen\n\n")
    lines.append("| Rang | Antwortoption | Gesamt | Richtig | Falsch |\n")
    lines.append("|------|---------------|--------|---------|--------|\n")
    
    for i, (option_text, counts) in enumerate(sorted_by_total[:20], 1):
        lines.append(f"| {i} | {option_text} | {counts['total']} | {counts['correct']} | {counts['incorrect']} |\n")
    
    lines.append("\n---\n\n")
    
    # Interessante Statistiken
    lines.append("## 📈 Interessante Statistiken\n\n")
    
    # Optionen mit höchster Richtig-Quote
    high_correct = [(opt, cnt) for opt, cnt in sorted_by_total if cnt['total'] >= 5 and cnt['correct'] > 0]
    high_correct_sorted = sorted(high_correct, key=lambda x: x[1]['correct'] / x[1]['total'], reverse=True)[:10]
    
    lines.append("### ✨ Top 10 Optionen mit höchster Richtig-Quote (min. 5 Vorkommen)\n\n")
    lines.append("| Antwortoption | Richtig-Quote | Gesamt |\n")
    lines.append("|---------------|---------------|--------|\n")
    for option_text, counts in high_correct_sorted:
        correct_pct = (counts['correct'] / counts['total'] * 100)
        lines.append(f"| {option_text} | {correct_pct:.1f}% | {counts['total']} |\n")
    
    lines.append("\n")
    
    # Optionen mit höchster Falsch-Quote
    high_incorrect = [(opt, cnt) for opt, cnt in sorted_by_total if cnt['total'] >= 5 and cnt['incorrect'] > 0]
    high_incorrect_sorted = sorted(high_incorrect, key=lambda x: x[1]['incorrect'] / x[1]['total'], reverse=True)[:10]
    
    lines.append("### 💀 Top 10 Optionen mit höchster Falsch-Quote (min. 5 Vorkommen)\n\n")
    lines.append("| Antwortoption | Falsch-Quote | Gesamt |\n")
    lines.append("|---------------|--------------|--------|\n")
    for option_text, counts in high_incorrect_sorted:
        incorrect_pct = (counts['incorrect'] / counts['total'] * 100)
        lines.append(f"| {option_text} | {incorrect_pct:.1f}% | {counts['total']} |\n")
    
    # Schreibe Datei
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print(f"✅ Markdown-Report erstellt: {output_path}")
    print(f"\n📊 Zusammenfassung:")
    print(f"   - Gesamt Optionen: {len(stats)}")
    print(f"   - Immer richtig: {len(always_correct)}")
    print(f"   - Immer falsch: {len(always_incorrect)}")
    print(f"   - Gemischt: {len(mixed)}")

if __name__ == "__main__":
    json_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
    output_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\ANSWER_OPTIONS_ANALYSIS.md"
    
    print("🔍 Analysiere Antwortoptionen...")
    stats = analyze_answer_options(json_path)
    
    print(f"📝 Generiere Markdown-Report...")
    generate_markdown_report(stats, output_path)
    
    print("\n✨ Analyse abgeschlossen!")

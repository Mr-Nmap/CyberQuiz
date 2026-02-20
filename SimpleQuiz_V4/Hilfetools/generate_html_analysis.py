"""
Konvertiert ANSWER_OPTIONS_ANALYSIS.md in eine interaktive HTML-Datei
mit sortierbaren Tabellen und Suchfunktion
"""
import json
from collections import defaultdict

def analyze_answer_options(json_path: str):
    """Analysiert alle Antwortoptionen"""
    
    with open(json_path, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    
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
            
            option_stats[option_text]['total'] += 1
            
            if option_id in correct_answers:
                option_stats[option_text]['correct'] += 1
            else:
                option_stats[option_text]['incorrect'] += 1
    
    return dict(option_stats)

def generate_html_report(stats, output_path):
    """Generiert interaktive HTML-Datei"""
    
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
    
    # HTML generieren
    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Security+ Quiz - Antwortoptionen Analyse</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #ffffff;
            padding: 20px;
            line-height: 1.6;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: rgba(22, 33, 62, 0.8);
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
        }}
        
        h1 {{
            color: #00d9ff;
            text-align: center;
            margin-bottom: 10px;
            font-size: 2.5em;
            text-shadow: 0 0 20px rgba(0, 217, 255, 0.5);
        }}
        
        .stats-summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #0f3460 0%, #16213e 100%);
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            border: 2px solid #00d9ff;
            transition: transform 0.3s;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 5px 20px rgba(0, 217, 255, 0.3);
        }}
        
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #00d9ff;
        }}
        
        .stat-label {{
            color: #aaaaaa;
            margin-top: 10px;
        }}
        
        .search-box {{
            margin: 30px 0;
            position: relative;
        }}
        
        .search-box input {{
            width: 100%;
            padding: 15px 20px;
            font-size: 16px;
            border: 2px solid #00d9ff;
            border-radius: 10px;
            background: #0f3460;
            color: #ffffff;
            outline: none;
            transition: all 0.3s;
        }}
        
        .search-box input:focus {{
            box-shadow: 0 0 20px rgba(0, 217, 255, 0.5);
        }}
        
        .section {{
            margin: 40px 0;
        }}
        
        h2 {{
            color: #00d9ff;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #00d9ff;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: #0f3460;
            border-radius: 10px;
            overflow: hidden;
        }}
        
        th {{
            background: linear-gradient(135deg, #00d9ff 0%, #00b8d4 100%);
            color: #1a1a2e;
            padding: 15px;
            text-align: left;
            font-weight: bold;
            cursor: pointer;
            user-select: none;
            position: relative;
        }}
        
        th:hover {{
            background: linear-gradient(135deg, #00b8d4 0%, #0097a7 100%);
        }}
        
        th::after {{
            content: ' ⇅';
            opacity: 0.5;
        }}
        
        th.sort-asc::after {{
            content: ' ▲';
            opacity: 1;
        }}
        
        th.sort-desc::after {{
            content: ' ▼';
            opacity: 1;
        }}
        
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #16213e;
        }}
        
        tr:hover {{
            background: rgba(0, 217, 255, 0.1);
        }}
        
        .percentage {{
            font-weight: bold;
        }}
        
        .high {{
            color: #4caf50;
        }}
        
        .medium {{
            color: #ff9800;
        }}
        
        .low {{
            color: #f44336;
        }}
        
        .tab-container {{
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }}
        
        .tab {{
            padding: 12px 24px;
            background: #0f3460;
            border: 2px solid #00d9ff;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: bold;
        }}
        
        .tab:hover {{
            background: #00d9ff;
            color: #1a1a2e;
        }}
        
        .tab.active {{
            background: #00d9ff;
            color: #1a1a2e;
        }}
        
        .tab-content {{
            display: none;
        }}
        
        .tab-content.active {{
            display: block;
        }}
        
        .footer {{
            text-align: center;
            margin-top: 50px;
            padding-top: 20px;
            border-top: 1px solid #00d9ff;
            color: #aaaaaa;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Security+ Quiz - Antwortoptionen Analyse</h1>
        
        <div class="stats-summary">
            <div class="stat-card">
                <div class="stat-number">{len(stats)}</div>
                <div class="stat-label">Gesamt Optionen</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(always_correct)}</div>
                <div class="stat-label">Immer richtig</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(always_incorrect)}</div>
                <div class="stat-label">Immer falsch</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(mixed)}</div>
                <div class="stat-label">Gemischt</div>
            </div>
        </div>
        
        <div class="search-box">
            <input type="text" id="globalSearch" placeholder="🔍 Suche nach Antwortoptionen..." onkeyup="globalSearchFunction()">
        </div>
        
        <div class="tab-container">
            <div class="tab active" onclick="showTab('all')">Alle Optionen</div>
            <div class="tab" onclick="showTab('correct')">Immer richtig</div>
            <div class="tab" onclick="showTab('incorrect')">Immer falsch</div>
            <div class="tab" onclick="showTab('mixed')">Gemischt</div>
        </div>
        
        <div id="all" class="tab-content active">
            <h2>📋 Alle Antwortoptionen (sortiert nach Häufigkeit)</h2>
            <table id="allTable">
                <thead>
                    <tr>
                        <th onclick="sortTable('allTable', 0)">Antwortoption</th>
                        <th onclick="sortTable('allTable', 1)">Gesamt</th>
                        <th onclick="sortTable('allTable', 2)">Als richtig</th>
                        <th onclick="sortTable('allTable', 3)">Als falsch</th>
                        <th onclick="sortTable('allTable', 4)">Richtig %</th>
                    </tr>
                </thead>
                <tbody>
"""
    
    for option_text, counts in sorted_by_total:
        total = counts['total']
        correct = counts['correct']
        incorrect = counts['incorrect']
        correct_pct = (correct / total * 100) if total > 0 else 0
        
        pct_class = 'high' if correct_pct >= 70 else ('medium' if correct_pct >= 30 else 'low')
        
        html += f"""                    <tr>
                        <td>{option_text}</td>
                        <td>{total}</td>
                        <td>{correct}</td>
                        <td>{incorrect}</td>
                        <td class="percentage {pct_class}">{correct_pct:.1f}%</td>
                    </tr>
"""
    
    html += """                </tbody>
            </table>
        </div>
        
        <div id="correct" class="tab-content">
            <h2>✅ Optionen die IMMER richtig sind</h2>
            <table id="correctTable">
                <thead>
                    <tr>
                        <th onclick="sortTable('correctTable', 0)">Antwortoption</th>
                        <th onclick="sortTable('correctTable', 1)">Vorkommen</th>
                    </tr>
                </thead>
                <tbody>
"""
    
    for option_text, counts in always_correct:
        html += f"""                    <tr>
                        <td>{option_text}</td>
                        <td>{counts['total']}</td>
                    </tr>
"""
    
    html += """                </tbody>
            </table>
        </div>
        
        <div id="incorrect" class="tab-content">
            <h2>❌ Optionen die IMMER falsch sind</h2>
            <table id="incorrectTable">
                <thead>
                    <tr>
                        <th onclick="sortTable('incorrectTable', 0)">Antwortoption</th>
                        <th onclick="sortTable('incorrectTable', 1)">Vorkommen</th>
                    </tr>
                </thead>
                <tbody>
"""
    
    for option_text, counts in always_incorrect:
        html += f"""                    <tr>
                        <td>{option_text}</td>
                        <td>{counts['total']}</td>
                    </tr>
"""
    
    html += """                </tbody>
            </table>
        </div>
        
        <div id="mixed" class="tab-content">
            <h2>🔀 Gemischte Optionen (manchmal richtig, manchmal falsch)</h2>
            <table id="mixedTable">
                <thead>
                    <tr>
                        <th onclick="sortTable('mixedTable', 0)">Antwortoption</th>
                        <th onclick="sortTable('mixedTable', 1)">Gesamt</th>
                        <th onclick="sortTable('mixedTable', 2)">Richtig</th>
                        <th onclick="sortTable('mixedTable', 3)">Falsch</th>
                        <th onclick="sortTable('mixedTable', 4)">Richtig %</th>
                    </tr>
                </thead>
                <tbody>
"""
    
    for option_text, counts in mixed:
        total = counts['total']
        correct = counts['correct']
        incorrect = counts['incorrect']
        correct_pct = (correct / total * 100) if total > 0 else 0
        pct_class = 'high' if correct_pct >= 70 else ('medium' if correct_pct >= 30 else 'low')
        
        html += f"""                    <tr>
                        <td>{option_text}</td>
                        <td>{total}</td>
                        <td>{correct}</td>
                        <td>{incorrect}</td>
                        <td class="percentage {pct_class}">{correct_pct:.1f}%</td>
                    </tr>
"""
    
    html += """                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>Generiert aus 735 Security+ Fragen | © 2026 CyberQuiz</p>
        </div>
    </div>
    
    <script>
        function showTab(tabName) {
            // Hide all tabs
            const contents = document.getElementsByClassName('tab-content');
            for (let content of contents) {
                content.classList.remove('active');
            }
            
            // Remove active from all tab buttons
            const tabs = document.getElementsByClassName('tab');
            for (let tab of tabs) {
                tab.classList.remove('active');
            }
            
            // Show selected tab
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
        }
        
        function sortTable(tableId, columnIndex) {
            const table = document.getElementById(tableId);
            const tbody = table.getElementsByTagName('tbody')[0];
            const rows = Array.from(tbody.getElementsByTagName('tr'));
            const th = table.getElementsByTagName('th')[columnIndex];
            
            // Determine sort direction
            const isAsc = th.classList.contains('sort-asc');
            
            // Remove all sort classes
            const allTh = table.getElementsByTagName('th');
            for (let header of allTh) {
                header.classList.remove('sort-asc', 'sort-desc');
            }
            
            // Add appropriate class
            th.classList.add(isAsc ? 'sort-desc' : 'sort-asc');
            
            // Sort rows
            rows.sort((a, b) => {
                const aValue = a.getElementsByTagName('td')[columnIndex].textContent;
                const bValue = b.getElementsByTagName('td')[columnIndex].textContent;
                
                // Try to parse as number
                const aNum = parseFloat(aValue);
                const bNum = parseFloat(bValue);
                
                if (!isNaN(aNum) && !isNaN(bNum)) {
                    return isAsc ? bNum - aNum : aNum - bNum;
                } else {
                    return isAsc ? bValue.localeCompare(aValue) : aValue.localeCompare(bValue);
                }
            });
            
            // Reappend rows
            rows.forEach(row => tbody.appendChild(row));
        }
        
        function globalSearchFunction() {
            const input = document.getElementById('globalSearch');
            const filter = input.value.toUpperCase();
            const tables = document.getElementsByTagName('table');
            
            for (let table of tables) {
                const tbody = table.getElementsByTagName('tbody')[0];
                const rows = tbody.getElementsByTagName('tr');
                
                for (let row of rows) {
                    const cells = row.getElementsByTagName('td');
                    let found = false;
                    
                    for (let cell of cells) {
                        if (cell.textContent.toUpperCase().indexOf(filter) > -1) {
                            found = true;
                            break;
                        }
                    }
                    
                    row.style.display = found ? '' : 'none';
                }
            }
        }
    </script>
</body>
</html>
"""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ HTML-Report erstellt: {output_path}")

if __name__ == "__main__":
    json_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
    output_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\ANSWER_OPTIONS_ANALYSIS.html"
    
    print("🔍 Analysiere Antwortoptionen...")
    stats = analyze_answer_options(json_path)
    
    print(f"📝 Generiere HTML-Report...")
    generate_html_report(stats, output_path)
    
    print("\n✨ HTML-Analyse abgeschlossen!")
    print(f"📂 Öffne die Datei im Browser: {output_path}")

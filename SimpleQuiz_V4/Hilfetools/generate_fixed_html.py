"""
Generiert komplett funktionierende HTML mit korrekter Sortierung und Daten-Anzeige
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

def escape_js_string(s):
    """Escaped String für JavaScript"""
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace("'", "\\'")

def generate_html(stats, output_path):
    """Generiert HTML mit allen Funktionen"""
    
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
    
    print(f"Kategorisiert: {len(always_correct)} immer richtig, {len(always_incorrect)} immer falsch, {len(mixed)} gemischt")
    
    # Generiere HTML-Tabellen als Strings
    all_table_html = generate_all_table_html(sorted_by_total)
    correct_table_html = generate_correct_table_html(always_correct)
    incorrect_table_html = generate_incorrect_table_html(always_incorrect)
    mixed_table_html = generate_mixed_table_html(mixed)
    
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
            <input type="text" id="globalSearch" placeholder="🔍 Suche nach Antwortoptionen...">
        </div>
        
        <div class="tab-container">
            <div class="tab active" data-tab="all">Alle Optionen</div>
            <div class="tab" data-tab="correct">Immer richtig</div>
            <div class="tab" data-tab="incorrect">Immer falsch</div>
            <div class="tab" data-tab="mixed">Gemischt</div>
        </div>
        
        <div id="all" class="tab-content active">
            <h2>📋 Alle Antwortoptionen (sortiert nach Häufigkeit)</h2>
            {all_table_html}
        </div>
        
        <div id="correct" class="tab-content">
            <h2>✅ Optionen die IMMER richtig sind</h2>
            {correct_table_html}
        </div>
        
        <div id="incorrect" class="tab-content">
            <h2>❌ Optionen die IMMER falsch sind</h2>
            {incorrect_table_html}
        </div>
        
        <div id="mixed" class="tab-content">
            <h2>🔀 Gemischte Optionen (manchmal richtig, manchmal falsch)</h2>
            {mixed_table_html}
        </div>
        
        <div class="footer">
            <p>Generiert aus 735 Security+ Fragen | © 2026 CyberQuiz</p>
        </div>
    </div>
    
    <script>
        document.addEventListener('DOMContentLoaded', function() {{
            setupEventListeners();
            attachAllSortListeners();
        }});
        
        function setupEventListeners() {{
            // Tab-Wechsel
            const tabs = document.querySelectorAll('.tab');
            tabs.forEach(tab => {{
                tab.addEventListener('click', function() {{
                    showTab(this.getAttribute('data-tab'));
                }});
            }});
            
            // Suche
            document.getElementById('globalSearch').addEventListener('keyup', globalSearchFunction);
        }}
        
        function showTab(tabName) {{
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            
            const content = document.getElementById(tabName);
            const tab = document.querySelector(`[data-tab="${{tabName}}"]`);
            
            if (content) content.classList.add('active');
            if (tab) tab.classList.add('active');
        }}
        
        function attachAllSortListeners() {{
            ['allTable', 'correctTable', 'incorrectTable', 'mixedTable'].forEach(tableId => {{
                const table = document.getElementById(tableId);
                if (!table) return;
                
                const headers = table.querySelectorAll('th');
                headers.forEach((header, index) => {{
                    header.addEventListener('click', () => sortTable(tableId, index));
                }});
            }});
        }}
        
        function sortTable(tableId, columnIndex) {{
            const table = document.getElementById(tableId);
            if (!table) return;
            
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));
            const th = table.querySelectorAll('th')[columnIndex];
            
            const isAsc = th.classList.contains('sort-asc');
            
            table.querySelectorAll('th').forEach(h => h.classList.remove('sort-asc', 'sort-desc'));
            th.classList.add(isAsc ? 'sort-desc' : 'sort-asc');
            
            rows.sort((a, b) => {{
                const aText = a.querySelectorAll('td')[columnIndex].textContent;
                const bText = b.querySelectorAll('td')[columnIndex].textContent;
                
                const aNum = parseFloat(aText.replace('%', ''));
                const bNum = parseFloat(bText.replace('%', ''));
                
                if (!isNaN(aNum) && !isNaN(bNum)) {{
                    return isAsc ? bNum - aNum : aNum - bNum;
                }} else {{
                    return isAsc ? bText.localeCompare(aText) : aText.localeCompare(bText);
                }}
            }});
            
            rows.forEach(row => tbody.appendChild(row));
        }}
        
        function globalSearchFunction() {{
            const filter = document.getElementById('globalSearch').value.toUpperCase();
            
            document.querySelectorAll('table').forEach(table => {{
                const rows = table.querySelectorAll('tbody tr');
                rows.forEach(row => {{
                    const text = row.textContent.toUpperCase();
                    row.style.display = text.includes(filter) ? '' : 'none';
                }});
            }});
        }}
    </script>
</body>
</html>
"""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ HTML erstellt: {output_path}")

def generate_all_table_html(sorted_data):
    """Generiert HTML für Alle Optionen Tabelle"""
    html = '<table id="allTable"><thead><tr>'
    html += '<th>Antwortoption</th><th>Gesamt</th><th>Als richtig</th><th>Als falsch</th><th>Richtig %</th>'
    html += '</tr></thead><tbody>'
    
    for option, counts in sorted_data:
        pct = (counts['correct'] / counts['total'] * 100) if counts['total'] > 0 else 0
        pct_class = 'high' if pct >= 70 else ('medium' if pct >= 30 else 'low')
        
        html += f'<tr><td>{escape_html(option)}</td><td>{counts["total"]}</td>'
        html += f'<td>{counts["correct"]}</td><td>{counts["incorrect"]}</td>'
        html += f'<td class="percentage {pct_class}">{pct:.1f}%</td></tr>'
    
    html += '</tbody></table>'
    return html

def generate_correct_table_html(data):
    """Generiert HTML für Immer Richtig Tabelle"""
    html = '<table id="correctTable"><thead><tr>'
    html += '<th>Antwortoption</th><th>Vorkommen</th>'
    html += '</tr></thead><tbody>'
    
    for option, counts in data:
        html += f'<tr><td>{escape_html(option)}</td><td>{counts["total"]}</td></tr>'
    
    html += '</tbody></table>'
    return html

def generate_incorrect_table_html(data):
    """Generiert HTML für Immer Falsch Tabelle"""
    html = '<table id="incorrectTable"><thead><tr>'
    html += '<th>Antwortoption</th><th>Vorkommen</th>'
    html += '</tr></thead><tbody>'
    
    for option, counts in data:
        html += f'<tr><td>{escape_html(option)}</td><td>{counts["total"]}</td></tr>'
    
    html += '</tbody></table>'
    return html

def generate_mixed_table_html(data):
    """Generiert HTML für Gemischt Tabelle"""
    html = '<table id="mixedTable"><thead><tr>'
    html += '<th>Antwortoption</th><th>Gesamt</th><th>Richtig</th><th>Falsch</th><th>Richtig %</th>'
    html += '</tr></thead><tbody>'
    
    for option, counts in data:
        pct = (counts['correct'] / counts['total'] * 100) if counts['total'] > 0 else 0
        pct_class = 'high' if pct >= 70 else ('medium' if pct >= 30 else 'low')
        
        html += f'<tr><td>{escape_html(option)}</td><td>{counts["total"]}</td>'
        html += f'<td>{counts["correct"]}</td><td>{counts["incorrect"]}</td>'
        html += f'<td class="percentage {pct_class}">{pct:.1f}%</td></tr>'
    
    html += '</tbody></table>'
    return html

def escape_html(text):
    """Escaped HTML-Zeichen"""
    return str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#39;')

if __name__ == "__main__":
    json_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
    output_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\ANSWER_OPTIONS_ANALYSIS.html"
    
    print("🔍 Analysiere Antwortoptionen...")
    stats = analyze_answer_options(json_path)
    
    print(f"📊 Gefunden: {len(stats)} einzigartige Optionen")
    print(f"📝 Generiere HTML...")
    generate_html(stats, output_path)
    
    print("\n✨ Fertig!")

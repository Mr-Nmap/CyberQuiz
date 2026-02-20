"""
Generiert funktionierende HTML-Analyse mit echten Daten
Basiert auf der getesteten ANSWER_OPTIONS_ANALYSIS_FIXED.html Struktur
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
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r')

def generate_working_html(stats, output_path):
    """Generiert funktionierende HTML mit echten Daten"""
    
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
    
    # Erstelle JavaScript-Daten-Objekt
    js_stats = "{\n"
    for i, (option_text, counts) in enumerate(sorted_by_total):
        escaped_text = escape_js_string(option_text)
        js_stats += f'        "{escaped_text}": {{"total": {counts["total"]}, "correct": {counts["correct"]}, "incorrect": {counts["incorrect"]}}}'
        if i < len(sorted_by_total) - 1:
            js_stats += ","
        js_stats += "\n"
    js_stats += "    }"
    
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
                <div class="stat-number" id="totalOptions">{len(stats)}</div>
                <div class="stat-label">Gesamt Optionen</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="alwaysCorrect">{len(always_correct)}</div>
                <div class="stat-label">Immer richtig</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="alwaysIncorrect">{len(always_incorrect)}</div>
                <div class="stat-label">Immer falsch</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="mixed">{len(mixed)}</div>
                <div class="stat-label">Gemischt</div>
            </div>
        </div>
        
        <div class="search-box">
            <input type="text" id="globalSearch" placeholder="🔍 Suche nach Antwortoptionen...">
        </div>
        
        <div class="tab-container" id="tabContainer">
            <div class="tab active" data-tab="all">Alle Optionen</div>
            <div class="tab" data-tab="correct">Immer richtig</div>
            <div class="tab" data-tab="incorrect">Immer falsch</div>
            <div class="tab" data-tab="mixed">Gemischt</div>
        </div>
        
        <div id="all" class="tab-content active">
            <h2>📋 Alle Antwortoptionen (sortiert nach Häufigkeit)</h2>
            <div id="allTableContainer"></div>
        </div>
        
        <div id="correct" class="tab-content">
            <h2>✅ Optionen die IMMER richtig sind</h2>
            <div id="correctTableContainer"></div>
        </div>
        
        <div id="incorrect" class="tab-content">
            <h2>❌ Optionen die IMMER falsch sind</h2>
            <div id="incorrectTableContainer"></div>
        </div>
        
        <div id="mixed" class="tab-content">
            <h2>🔀 Gemischte Optionen (manchmal richtig, manchmal falsch)</h2>
            <div id="mixedTableContainer"></div>
        </div>
        
        <div class="footer">
            <p>Generiert aus 735 Security+ Fragen | © 2026 CyberQuiz</p>
        </div>
    </div>
    
    <script>
        // Echte Daten aus questions.json
        const analysisData = {{
            stats: {js_stats},
            alwaysCorrect: [],
            alwaysIncorrect: [],
            mixed: []
        }};
        
        // Initialisierung
        document.addEventListener('DOMContentLoaded', function() {{
            // Kategorisiere Daten
            for (const [option, counts] of Object.entries(analysisData.stats)) {{
                if (counts.correct > 0 && counts.incorrect === 0) {{
                    analysisData.alwaysCorrect.push([option, counts]);
                }} else if (counts.incorrect > 0 && counts.correct === 0) {{
                    analysisData.alwaysIncorrect.push([option, counts]);
                }} else {{
                    analysisData.mixed.push([option, counts]);
                }}
            }}
            
            // Event Listeners
            setupEventListeners();
            
            // Generiere Tabellen
            generateTables();
        }});
        
        function setupEventListeners() {{
            // Tab-Wechsel
            const tabs = document.querySelectorAll('.tab');
            tabs.forEach(tab => {{
                tab.addEventListener('click', function() {{
                    const tabName = this.getAttribute('data-tab');
                    showTab(tabName);
                }});
            }});
            
            // Suche
            const searchInput = document.getElementById('globalSearch');
            if (searchInput) {{
                searchInput.addEventListener('keyup', globalSearchFunction);
            }}
        }}
        
        function showTab(tabName) {{
            // Verstecke alle Tab-Contents
            const contents = document.querySelectorAll('.tab-content');
            contents.forEach(content => {{
                content.classList.remove('active');
            }});
            
            // Entferne active von allen Tabs
            const tabs = document.querySelectorAll('.tab');
            tabs.forEach(tab => {{
                tab.classList.remove('active');
            }});
            
            // Zeige gewählten Tab
            const selectedContent = document.getElementById(tabName);
            if (selectedContent) {{
                selectedContent.classList.add('active');
            }}
            
            // Aktiviere gewählten Tab-Button
            const selectedTab = document.querySelector(`[data-tab="${{tabName}}"]`);
            if (selectedTab) {{
                selectedTab.classList.add('active');
            }}
        }}
        
        function generateTables() {{
            generateAllTable();
            generateCorrectTable();
            generateIncorrectTable();
            generateMixedTable();
        }}
        
        function generateAllTable() {{
            const container = document.getElementById('allTableContainer');
            let html = '<table id="allTable"><thead><tr>';
            html += '<th data-column="0">Antwortoption</th>';
            html += '<th data-column="1">Gesamt</th>';
            html += '<th data-column="2">Als richtig</th>';
            html += '<th data-column="3">Als falsch</th>';
            html += '<th data-column="4">Richtig %</th>';
            html += '</tr></thead><tbody>';
            
            const sorted = Object.entries(analysisData.stats).sort((a, b) => b[1].total - a[1].total);
            
            for (const [option, counts] of sorted) {{
                const pct = (counts.correct / counts.total * 100).toFixed(1);
                const pctClass = pct >= 70 ? 'high' : (pct >= 30 ? 'medium' : 'low');
                
                html += '<tr>';
                html += `<td>${{option}}</td>`;
                html += `<td>${{counts.total}}</td>`;
                html += `<td>${{counts.correct}}</td>`;
                html += `<td>${{counts.incorrect}}</td>`;
                html += `<td class="percentage ${{pctClass}}">${{pct}}%</td>`;
                html += '</tr>';
            }}
            
            html += '</tbody></table>';
            container.innerHTML = html;
            
            // Event Listeners für Sortierung hinzufügen
            attachSortListeners('allTable');
        }}
        
        function generateCorrectTable() {{
            const container = document.getElementById('correctTableContainer');
            let html = '<table id="correctTable"><thead><tr>';
            html += '<th data-column="0">Antwortoption</th>';
            html += '<th data-column="1">Vorkommen</th>';
            html += '</tr></thead><tbody>';
            
            for (const [option, counts] of analysisData.alwaysCorrect) {{
                html += '<tr>';
                html += `<td>${{option}}</td>`;
                html += `<td>${{counts.total}}</td>`;
                html += '</tr>';
            }}
            
            html += '</tbody></table>';
            container.innerHTML = html;
            
            // Event Listeners für Sortierung hinzufügen
            attachSortListeners('correctTable');
        }}
        
        function generateIncorrectTable() {{
            const container = document.getElementById('incorrectTableContainer');
            let html = '<table id="incorrectTable"><thead><tr>';
            html += '<th data-column="0">Antwortoption</th>';
            html += '<th data-column="1">Vorkommen</th>';
            html += '</tr></thead><tbody>';
            
            for (const [option, counts] of analysisData.alwaysIncorrect) {{
                html += '<tr>';
                html += `<td>${{option}}</td>`;
                html += `<td>${{counts.total}}</td>`;
                html += '</tr>';
            }}
            
            html += '</tbody></table>';
            container.innerHTML = html;
            
            // Event Listeners für Sortierung hinzufügen
            attachSortListeners('incorrectTable');
        }}
        
        function generateMixedTable() {{
            const container = document.getElementById('mixedTableContainer');
            let html = '<table id="mixedTable"><thead><tr>';
            html += '<th data-column="0">Antwortoption</th>';
            html += '<th data-column="1">Gesamt</th>';
            html += '<th data-column="2">Richtig</th>';
            html += '<th data-column="3">Falsch</th>';
            html += '<th data-column="4">Richtig %</th>';
            html += '</tr></thead><tbody>';
            
            for (const [option, counts] of analysisData.mixed) {{
                const pct = (counts.correct / counts.total * 100).toFixed(1);
                const pctClass = pct >= 70 ? 'high' : (pct >= 30 ? 'medium' : 'low');
                
                html += '<tr>';
                html += `<td>${{option}}</td>`;
                html += `<td>${{counts.total}}</td>`;
                html += `<td>${{counts.correct}}</td>`;
                html += `<td>${{counts.incorrect}}</td>`;
                html += `<td class="percentage ${{pctClass}}">${{pct}}%</td>`;
                html += '</tr>';
            }}
            
            html += '</tbody></table>';
            container.innerHTML = html;
            
            // Event Listeners für Sortierung hinzufügen
            attachSortListeners('mixedTable');
        }}
        
        function attachSortListeners(tableId) {{
            const table = document.getElementById(tableId);
            if (!table) return;
            
            const headers = table.getElementsByTagName('th');
            for (let i = 0; i < headers.length; i++) {{
                const header = headers[i];
                const columnIndex = parseInt(header.getAttribute('data-column'));
                
                header.addEventListener('click', function() {{
                    sortTable(tableId, columnIndex);
                }});
            }}
        }}
        
        function sortTable(tableId, columnIndex) {{
            const table = document.getElementById(tableId);
            if (!table) return;
            
            const tbody = table.getElementsByTagName('tbody')[0];
            const rows = Array.from(tbody.getElementsByTagName('tr'));
            const th = table.getElementsByTagName('th')[columnIndex];
            
            const isAsc = th.classList.contains('sort-asc');
            
            // Entferne alle Sort-Klassen
            const allTh = table.getElementsByTagName('th');
            for (let header of allTh) {{
                header.classList.remove('sort-asc', 'sort-desc');
            }}
            
            // Füge neue Klasse hinzu
            th.classList.add(isAsc ? 'sort-desc' : 'sort-asc');
            
            // Sortiere
            rows.sort((a, b) => {{
                const aValue = a.getElementsByTagName('td')[columnIndex].textContent;
                const bValue = b.getElementsByTagName('td')[columnIndex].textContent;
                
                const aNum = parseFloat(aValue);
                const bNum = parseFloat(bValue);
                
                if (!isNaN(aNum) && !isNaN(bNum)) {{
                    return isAsc ? bNum - aNum : aNum - bNum;
                }} else {{
                    return isAsc ? bValue.localeCompare(aValue) : aValue.localeCompare(bValue);
                }}
            }});
            
            // Füge sortierte Zeilen wieder ein
            rows.forEach(row => tbody.appendChild(row));
        }}
        
        function globalSearchFunction() {{
            const input = document.getElementById('globalSearch');
            const filter = input.value.toUpperCase();
            const tables = document.getElementsByTagName('table');
            
            for (let table of tables) {{
                const tbody = table.getElementsByTagName('tbody')[0];
                if (!tbody) continue;
                
                const rows = tbody.getElementsByTagName('tr');
                
                for (let row of rows) {{
                    const cells = row.getElementsByTagName('td');
                    let found = false;
                    
                    for (let cell of cells) {{
                        if (cell.textContent.toUpperCase().indexOf(filter) > -1) {{
                            found = true;
                            break;
                        }}
                    }}
                    
                    row.style.display = found ? '' : 'none';
                }}
            }}
        }}
    </script>
</body>
</html>
"""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Funktionierende HTML erstellt: {output_path}")

if __name__ == "__main__":
    json_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
    output_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\ANSWER_OPTIONS_ANALYSIS.html"
    
    print("🔍 Analysiere Antwortoptionen aus questions.json...")
    stats = analyze_answer_options(json_path)
    
    print(f"📊 Gefunden: {len(stats)} einzigartige Optionen")
    print(f"📝 Generiere funktionierende HTML...")
    generate_working_html(stats, output_path)
    
    print("\n✨ Fertig! HTML mit allen Funktionen erstellt.")

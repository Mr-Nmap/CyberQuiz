"""Korrigiert die letzten 2 fehlenden Fragen: 720 und 728"""
import json, shutil
from datetime import datetime

qp = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
bp = qp.replace('.json', f'_backup_fix720_728_{ts}.json')
shutil.copy2(qp, bp)
print(f"Backup: {bp}\n")

with open(qp, 'r', encoding='utf-8') as f:
    q = json.load(f)

qm = {x['question_number']: x for x in q}

# Prüfe ob Fragen existieren
print("Prüfe Fragen 720 und 728...")
for qn in [720, 728]:
    if qn in qm:
        print(f"Q{qn}: Existiert, Explanation-Länge: {len(qm[qn].get('explanation', ''))}")
    else:
        print(f"Q{qn}: NICHT GEFUNDEN in questions.json")

# Korrigiere nur existierende Fragen
exp = {
    720: "SCAP (Security Content Automation Protocol) is a suite of specifications that standardizes security content for automated vulnerability management. SCAP enables automated scanning, configuration checking, and compliance reporting through standards like CVE (Common Vulnerabilities and Exposures), CVSS (Common Vulnerability Scoring System), and OVAL (Open Vulnerability and Assessment Language). Organizations use SCAP to automate security assessments and ensure consistent vulnerability management across their infrastructure.",
    728: "Bug bounty programs are crowdsourced security initiatives where organizations invite external security researchers to find and responsibly disclose vulnerabilities in exchange for rewards. This approach leverages the global security community expertise to identify security issues before malicious actors can exploit them. Popular bug bounty platforms include HackerOne, Bugcrowd, and Synack. Bug bounties complement traditional security testing by providing continuous, diverse security assessment from independent researchers worldwide."
}

cnt = 0
for qn, e in exp.items():
    if qn in qm:
        qm[qn]['explanation'] = e
        cnt += 1
        print(f"✅ Q{qn} korrigiert")
    else:
        print(f"⚠️ Q{qn} nicht in questions.json gefunden - übersprungen")

with open(qp, 'w', encoding='utf-8') as f:
    json.dump(list(qm.values()), f, indent=2, ensure_ascii=False)

print(f"\n✅ {cnt} Fragen korrigiert")
print(f"💾 Backup: {bp}")

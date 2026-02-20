"""Korrigiert Fragen 720 und 728 basierend auf User-Input"""
import json
import shutil
from datetime import datetime

qp = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
bp = qp.replace('.json', f'_backup_q720_q728_{ts}.json')
shutil.copy2(qp, bp)
print(f"Backup: {bp}\n")

with open(qp, 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Suche nach Fragen mit id oder question_number 720 und 728
q720 = None
q728 = None

for q in questions:
    qid = q.get('id') or q.get('question_number')
    if qid == 720:
        q720 = q
    elif qid == 728:
        q728 = q

print("Gefundene Fragen:")
if q720:
    print(f"✓ Q720 gefunden (id={q720.get('id')}, question_number={q720.get('question_number')})")
else:
    print("✗ Q720 NICHT gefunden")

if q728:
    print(f"✓ Q728 gefunden (id={q728.get('id')}, question_number={q728.get('question_number')})")
else:
    print("✗ Q728 NICHT gefunden")

print()

# Korrigiere die Explanations
exp720 = "SCAP (Security Content Automation Protocol) is designed to automate vulnerability management, configuration assessment, and compliance checking. According to CompTIA Security+ SY0-701, SCAP standardizes how vulnerability information is expressed, measured, and shared, allowing security tools to automatically scan systems, identify weaknesses, and assess compliance against predefined baselines. SCAP integrates multiple standards such as CVE, CVSS, CPE, and XCCDF, enabling automated vulnerability scanning, scoring, and reporting across large environments. This makes it a core technology for continuous vulnerability management and compliance automation. CVE (A) is a catalog of known vulnerabilities, not an automation framework. OSINT (C) provides publicly available intelligence but does not automate remediation or assessment. CVSS (D) provides severity scoring but does not automate vulnerability management. Because SCAP enables automated identification, assessment, and reporting of vulnerabilities, the correct answer is B: SCAP."

exp728 = "This scenario describes a bug bounty program, which invites external security researchers to responsibly identify and report vulnerabilities in an organization's systems. CompTIA Security+ SY0-701 defines bug bounty programs as structured initiatives that reward researchers for discovering and disclosing security flaws before they can be exploited by malicious actors. Bug bounty programs extend security testing beyond internal teams and provide continuous, real-world testing of public-facing assets. They are particularly effective for identifying zero-day vulnerabilities, logic flaws, and edge-case issues that automated tools may miss. Red teaming (B) is a controlled, internal or contracted adversarial exercise, not an open invitation. Open-source intelligence (C) involves gathering publicly available information, not vulnerability reporting. Third-party information sharing (D) refers to sharing threat intelligence, not soliciting vulnerability reports. Because the CISO is inviting the broader security community to report vulnerabilities, the correct answer is A: Bug bounty."

cnt = 0
if q720:
    q720['explanation'] = exp720
    cnt += 1
    print(f"✅ Q720 Explanation aktualisiert")

if q728:
    q728['explanation'] = exp728
    cnt += 1
    print(f"✅ Q728 Explanation aktualisiert")

# Speichern
with open(qp, 'w', encoding='utf-8') as f:
    json.dump(questions, f, indent=2, ensure_ascii=False)

print(f"\n✅ {cnt}/2 Fragen erfolgreich korrigiert")
print(f"💾 Backup: {bp}")

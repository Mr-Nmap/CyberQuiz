"""Batch 4 (FINAL): Korrigiert letzte 29 Explanations (Fragen 468-728)"""
import json, shutil
from datetime import datetime

qp = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
bp = qp.replace('.json', f'_backup_batch4_final_{ts}.json')
shutil.copy2(qp, bp)
print(f"Backup: {bp}\n")

with open(qp, 'r', encoding='utf-8') as f:
    q = json.load(f)

qm = {x['question_number']: x for x in q}

# Batch 4 (FINAL): 29 Explanations
exp = {
468: "Geofencing creates virtual geographic boundaries using GPS/RFID to trigger automated actions when devices cross boundaries. Organizations use geofencing for location-based access control, theft detection, and policy enforcement on mobile devices.",
469: "Permission restrictions implement least privilege by limiting user access to only necessary resources. This reduces insider threat risk by preventing unauthorized data access and limiting damage from compromised accounts.",
471: "Full disk encryption protects all data on storage devices. FDE encrypts entire disks including OS and files, ensuring data remains protected if devices are lost or stolen. Common solutions include BitLocker, FileVault, and LUKS.",
473: "Patching applies vendor security updates to fix known vulnerabilities. It directly addresses root causes and is the most effective remediation for discovered vulnerabilities on company systems.",
474: "Attestations of compliance are formal vendor certifications of meeting security standards. Organizations request attestations (SOC 2, ISO 27001, PCI DSS) to verify vendor security practices and support compliance.",
475: "IP geolocation identifies geographic locations of IP addresses to block traffic from high-risk regions. This reduces attack surface by blocking known threat sources, though VPNs can bypass this control.",
476: "Encryption protects sensitive data in transit across geographic locations. Even if intercepted, encrypted data remains unreadable without decryption keys. Common protocols include TLS/SSL for web traffic and IPsec for VPNs.",
478: "SSH replaces insecure Telnet for network device management. Telnet transmits cleartext while SSH provides encryption, authentication, and integrity protection for secure remote administration.",
481: "EDR (Endpoint Detection and Response) is a technical security control using technology to protect systems and detect threats. This differs from administrative controls (policies) and physical controls (locks, guards).",
483: "Microservices architecture provides scalability (handling growing workloads by scaling individual services independently) and compartmentalization (isolating components to limit security breach impact).",
484: "SSH tunneling encrypts legacy protocol traffic within SSH connections. This protects data during transmission without requiring changes to legacy servers, providing encryption, authentication, and integrity.",
485: "Attack surface reduction eliminates unnecessary services and closes unused ports to minimize potential attacker entry points. This proactive approach simplifies security management and is more effective than securing every service.",
486: "Passive reconnaissance collects publicly available information without direct target interaction. Analyzing website content is passive because it uses only public information and cannot be detected by targets.",
487: "Organizational risk tolerance determines vulnerability remediation urgency and approach. Low tolerance requires immediate fixes while higher tolerance may accept temporary risk with compensating controls.",
491: "Jump servers (bastion hosts) provide secure, controlled access to systems in different security zones. They offer centralized authentication, authorization, and audit logging for privileged access management.",
492: "Full disk encryption encrypts all data on employee laptops, protecting information if devices are lost or stolen. FDE encrypts entire storage devices including operating systems and all files.",
494: "Patching applies security updates to fix vulnerabilities. It directly addresses root causes and is the most effective remediation action for known vulnerabilities discovered on company systems.",
495: "Attestations of compliance are formal vendor certifications of meeting security standards and regulations. CIOs request attestations to verify vendor security practices and support organizational compliance requirements.",
496: "IP geolocation identifies geographic locations of IP addresses to block traffic from high-risk regions. This reduces attack surface by blocking known threat sources from countries with high cybercrime rates.",
497: "Encryption protects sensitive data in transit across geographically dispersed sites. Even if data is intercepted during transmission, it remains unreadable without proper decryption keys.",
498: "SSH replaces insecure Telnet for network device management. While Telnet transmits data in cleartext, SSH provides encrypted communication, authentication, and integrity protection.",
499: "EDR (Endpoint Detection and Response) solutions belong to the technical security category. Technical controls use technology to protect systems, as opposed to administrative (policies) or physical (locks) controls.",
500: "Microservices architecture provides improved scalability (handling growing workloads by scaling individual services) and increased compartmentalization (isolating components to limit breach impact).",
501: "SSH tunneling encrypts legacy FTP traffic within SSH connections, protecting financial data without requiring FTP server changes. It provides encryption, authentication, and integrity for insecure protocols.",
595: "Attack surface reduction focuses on eliminating unnecessary services and closing unused ports. The penetration test guidance recommends removing unneeded services to minimize potential entry points for attackers.",
644: "Passive reconnaissance involves collecting publicly available information without direct target interaction. Downloading and analyzing website content is passive OSINT because it uses only public information.",
703: "Organizational risk tolerance is the primary factor determining vulnerability remediation priority and urgency. It influences how quickly and aggressively vulnerabilities are addressed based on business impact.",
720: "SCAP (Security Content Automation Protocol) automates vulnerability management through standardized security content. It enables automated scanning, configuration checking, and compliance reporting using CVE, CVSS, and OVAL standards.",
728: "Bug bounty programs are crowdsourced security initiatives inviting external researchers to find vulnerabilities for rewards. This leverages global security community expertise to identify issues before malicious exploitation."
}

cnt = 0
for qn, e in exp.items():
    # Handle both int and string question numbers
    qn_int = int(qn) if isinstance(qn, str) else qn
    if qn_int in qm:
        qm[qn_int]['explanation'] = e
        cnt += 1
        print(f"✅ Q{qn_int}")

with open(qp, 'w', encoding='utf-8') as f:
    json.dump(list(qm.values()), f, indent=2, ensure_ascii=False)

print(f"\n✅ BATCH 4 (FINAL): {cnt}/29 Explanations korrigiert")
print(f"💾 Backup: {bp}")
print("\n" + "="*80)
print("🎉 ALLE BATCHES ABGESCHLOSSEN!")
print("="*80)

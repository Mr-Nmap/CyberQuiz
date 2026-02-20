"""Batch 3: Korrigiert 30 Explanations (Fragen 433-466)"""
import json, shutil
from datetime import datetime

qp = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
bp = qp.replace('.json', f'_backup_batch3_{ts}.json')
shutil.copy2(qp, bp)
print(f"Backup: {bp}\n")

with open(qp, 'r', encoding='utf-8') as f:
    q = json.load(f)

qm = {x['question_number']: x for x in q}

# Batch 3: 30 Explanations
exp = {
433: "Cold sites provide basic infrastructure (building, power, cooling, network) but no equipment or data. Organizations use cold sites for disaster recovery when they can tolerate longer recovery times. Cold sites are the least expensive DR option but require the longest time to become operational.",
434: "Rogue access points are unauthorized wireless APs that bypass security controls. Employees accessing blocked content indicates connection through an unauthorized AP without content filtering. Rogue APs are serious security threats that circumvent network security policies.",
435: "Separation of duties prevents fraud by dividing critical functions among different people. No single person has complete control over a process, making fraud easier to detect. This differs from job rotation and mandatory vacation policies.",
436: "Channel overlap causes wireless interference when APs use overlapping frequency channels. After WLAN upgrades, improper channel configuration leads to connectivity issues. Proper channel planning uses non-overlapping channels (1, 6, 11 for 2.4GHz).",
437: "hping3 is a packet crafting tool for firewall testing and network security assessment. Security analysts use hping3 to test firewall rules and verify security controls by crafting custom TCP/IP packets.",
438: "Tokenization replaces sensitive credit card data with non-sensitive tokens, reducing PCI DSS scope. Unlike encryption, tokens have no mathematical relationship to original data and are useless if stolen, making it ideal for safely storing customer payment information.",
439: "Password spraying tries commonly used passwords against many accounts, staying below lockout thresholds. This differs from brute force (many passwords against one account) and is harder to detect because it appears as normal failed login attempts.",
440: "Secure Web Gateways protect remote workers by filtering web traffic, blocking malicious sites, and enforcing security policies. SWGs provide URL filtering, malware protection, and DLP for users accessing the internet from any location.",
441: "Screen locks prevent unauthorized device access while remote wipe allows data deletion if devices cannot be recovered. Together, these MDM controls protect both device access and data confidentiality for lost company phones.",
443: "Impersonation is social engineering where attackers pretend to be trusted individuals to manipulate victims. Risk register items involving impersonation address threats from attackers posing as executives, IT staff, or other trusted entities.",
444: "GDPR distinguishes between controllers (determine purposes and means of processing) and processors (act on behalf of controllers). This role distinction determines legal obligations, responsibilities, and liabilities under data privacy regulations.",
445: "Playbooks provide step-by-step incident response procedures for Security Operations Centers. They ensure consistent responses, reduce response time, and enable junior analysts to handle complex incidents effectively.",
446: "Due diligence involves researching applicable laws and regulations for information security. Organizations must understand legal requirements, compliance obligations, and regulatory frameworks to ensure compliance and reduce legal risk.",
447: "Exposure factor quantifies the percentage of asset value lost in security incidents. Organizations use exposure factor to prioritize vulnerability remediation based on potential business impact and financial loss.",
448: "Jump servers (bastion hosts) provide secure, controlled access to systems in different security zones. They offer centralized authentication, authorization, and audit logging for privileged access management and remote administration.",
449: "Full disk encryption protects all laptop data if devices are lost or stolen. FDE encrypts the entire storage device including OS and files. Common solutions include BitLocker, FileVault, and LUKS.",
450: "Patching fixes known vulnerabilities by applying vendor-provided security updates. It directly addresses root causes and is the most effective remediation for discovered website vulnerabilities.",
451: "Attestations of compliance are formal vendor certifications of meeting security standards. CIOs request attestations (SOC 2, ISO 27001, PCI DSS) to verify vendor security practices and support compliance requirements.",
454: "IP geolocation identifies geographic locations of IP addresses to block traffic from high-risk regions. This reduces attack surface by blocking known threat sources, though VPNs can bypass this control.",
455: "Encryption protects data in transit across dispersed sites. Even if intercepted, encrypted data remains unreadable without decryption keys. Common protocols include TLS/SSL and IPsec.",
456: "SSH replaces insecure Telnet for network device management. While Telnet transmits cleartext, SSH provides encryption, authentication, and integrity protection for secure remote administration.",
457: "EDR (Endpoint Detection and Response) is a technical security control using technology to protect systems. This differs from administrative controls (policies) and physical controls (locks, guards).",
458: "Microservices architecture provides scalability (handling growing workloads by scaling individual services) and compartmentalization (isolating components to limit breach impact and failures).",
459: "SSH tunneling encrypts legacy FTP traffic within SSH connections, protecting financial data without requiring FTP server changes. It provides encryption, authentication, and integrity for insecure protocols.",
460: "Attack surface reduction eliminates unnecessary services and closes unused ports to minimize attacker entry points. This proactive approach is more effective than trying to secure every possible service.",
461: "Passive reconnaissance collects publicly available information without direct target interaction. Website content analysis is passive because it uses only public information and cannot be detected by targets.",
462: "Organizational risk tolerance determines vulnerability remediation urgency. Low tolerance requires immediate fixes while higher tolerance may accept temporary risk with compensating controls, influenced by regulations and business impact.",
463: "SCAP (Security Content Automation Protocol) standardizes security content for automated vulnerability management. It enables automated scanning, configuration checking, and compliance reporting through CVE, CVSS, and OVAL standards.",
466: "Bug bounty programs crowdsource security testing by inviting researchers to find vulnerabilities for rewards. This leverages global security community expertise to identify issues before malicious exploitation."
}

cnt = 0
for qn, e in exp.items():
    if qn in qm:
        qm[qn]['explanation'] = e
        cnt += 1
        print(f"✅ Q{qn}")

with open(qp, 'w', encoding='utf-8') as f:
    json.dump(list(qm.values()), f, indent=2, ensure_ascii=False)

print(f"\n✅ Batch 3: {cnt}/30 Explanations korrigiert")
print(f"💾 Backup: {bp}")

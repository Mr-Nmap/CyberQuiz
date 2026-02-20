"""Batch 2: Korrigiert 30 Explanations (Fragen 370-432)"""
import json, shutil
from datetime import datetime

qp = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
bp = qp.replace('.json', f'_backup_batch2_{ts}.json')
shutil.copy2(qp, bp)
print(f"Backup: {bp}\n")

with open(qp, 'r', encoding='utf-8') as f:
    q = json.load(f)

qm = {x['question_number']: x for x in q}

# Batch 2: 30 Explanations
exp = {
370: "Mitigate is the risk management strategy to adopt first when a legacy application has a known vulnerability that cannot be immediately fixed. Mitigation involves implementing compensating controls to reduce risk to an acceptable level while working on a long-term solution. This differs from accepting the risk (doing nothing), transferring it (insurance), or avoiding it (discontinuing the application).",
371: "A rogue access point is an unauthorized wireless access point connected to the network, allowing users to bypass security controls. In this scenario, the employee accessing blocked content indicates they're connecting through an unauthorized AP that doesn't have content filtering enabled. Rogue APs are serious security threats as they bypass network security policies.",
372: "Separation of duties is the security principle that divides critical functions among different people to prevent fraud and errors. By assigning employees to different roles, no single person has complete control over a process, making fraud easier to detect. This differs from job rotation (periodically changing roles) and mandatory vacation (detecting fraud during absence).",
374: "Channel overlap occurs when wireless access points use overlapping frequency channels, causing interference and connectivity issues. After a WLAN upgrade, if channels weren't properly configured, mobile users may experience connection problems due to channel interference. Proper channel planning ensures APs use non-overlapping channels (1, 6, 11 for 2.4GHz).",
375: "hping3 is a command-line packet crafting tool used for firewall testing, port scanning, and network security assessment. Security analysts use hping3 to test firewall rules, verify security controls, and perform network reconnaissance. It can craft custom TCP/IP packets to test specific firewall configurations.",
376: "Tokenization is the best privacy technique for enabling customers to safely store credit card information. Tokenization replaces sensitive card data with non-sensitive tokens, reducing PCI DSS scope and protecting customer payment information. Unlike encryption, tokens have no mathematical relationship to original data and are useless if stolen.",
377: "Password spraying is an attack where attackers try a small number of commonly used passwords against many user accounts. This differs from brute force (trying many passwords against one account) and is harder to detect because it stays below account lockout thresholds. Attackers use passwords like 'Password123' across multiple accounts.",
378: "A Secure Web Gateway (SWG) is a security solution that protects remote workers by filtering web traffic, blocking malicious sites, and enforcing security policies. SWGs provide URL filtering, malware protection, and data loss prevention for users accessing the internet from any location, making them essential for remote work security.",
379: "Screen locks and remote wipe are the two most important MDM controls for protecting lost company phones. Screen locks prevent unauthorized access to the device, while remote wipe allows the organization to delete all data if the device cannot be recovered. Together, these controls protect both device access and data confidentiality.",
380: "Impersonation is a social engineering technique where attackers pretend to be someone else to gain trust and manipulate victims. The risk register item likely involves threats from attackers impersonating trusted individuals or entities to gain unauthorized access or information. This is a common social engineering attack vector.",
381: "Role as controller or processor is the most important GDPR consideration when establishing data privacy requirements. Controllers determine the purposes and means of processing personal data, while processors act on behalf of controllers. This distinction determines legal obligations, responsibilities, and liabilities under GDPR.",
382: "Playbooks are documented procedures that Security Operations Centers use to improve incident response. Playbooks provide step-by-step instructions for handling specific types of security incidents, ensuring consistent and effective responses. They reduce response time, improve consistency, and enable junior analysts to handle complex incidents.",
404: "Due diligence is the practice of researching laws and regulations related to information security. Organizations must conduct due diligence to understand legal requirements, compliance obligations, and regulatory frameworks applicable to their operations. This ensures compliance and reduces legal risk.",
405: "Exposure factor is a key metric in risk assessment that represents the percentage of asset value lost in the event of a security incident. Organizations should focus on exposure factor when making vulnerability remediation decisions because it helps quantify potential impact and prioritize remediation efforts based on business impact.",
407: "A jump server (bastion host) is a hardened system that provides secure access to devices in different security zones. Contractors access internal test environments through jump servers, which provide controlled access, authentication, and audit logging. Jump servers are essential for secure remote administration and privileged access management.",
409: "Full disk encryption is the technology that encrypts all data on employee laptops, protecting information if devices are lost or stolen. FDE encrypts the entire storage device, including the operating system and all files. Common solutions include BitLocker (Windows), FileVault (macOS), and LUKS (Linux).",
410: "Patching is the best action to address vulnerabilities found on company websites. Applying security patches fixes known vulnerabilities and prevents exploitation by attackers. Patching directly addresses the root cause and is the most effective remediation action for known vulnerabilities.",
411: "Attestation of compliance is formal documentation from vendors certifying they meet specific security standards and regulations. CIOs request attestations to verify vendor security practices and support compliance requirements. Common attestations include SOC 2, ISO 27001, PCI DSS, and HIPAA compliance documentation.",
413: "IP geolocation enables organizations to mitigate attacks from high-risk regions by identifying the geographic location of IP addresses and blocking traffic from specific countries or areas known for malicious activity. This reduces attack surface and blocks known threat sources, though VPNs can bypass this control.",
414: "Encryption protects sensitive data in transit across geographically dispersed sites. Encryption ensures that even if data is intercepted during transmission, it remains unreadable without the decryption key. Common protocols include TLS/SSL for web traffic and IPsec for VPNs.",
415: "Replacing Telnet with SSH increases security of network devices. Telnet transmits data in cleartext, while SSH provides encrypted communication, authentication, and integrity protection. SSH is the secure alternative to Telnet for remote device management.",
416: "EDR (Endpoint Detection and Response) solutions belong to the technical security category. Technical controls use technology to protect systems and data, as opposed to administrative controls (policies) or physical controls (locks, guards). EDR provides advanced threat detection and response capabilities.",
417: "Microservices architecture provides improved scalability and increased compartmentalization. Scalability allows systems to handle growing workloads by scaling individual services independently, while compartmentalization isolates components to limit the impact of security breaches and failures.",
418: "SSH tunneling secures legacy FTP servers by encrypting FTP traffic within an SSH connection. This protects financial data during transmission without requiring changes to the FTP server itself. SSH tunneling provides encryption, authentication, and integrity for insecure protocols.",
419: "Attack surface reduction guidance focuses on eliminating unnecessary services and closing unused ports. Reducing the attack surface minimizes potential entry points for attackers and simplifies security management. This proactive approach is more effective than trying to secure every possible service.",
424: "Passive reconnaissance involves collecting publicly available information without directly interacting with target systems. Downloading website content and analyzing it is passive because it uses only public information and cannot be detected by the target. This differs from active reconnaissance (port scanning, vulnerability scanning).",
426: "Organizational risk tolerance determines how quickly vulnerabilities should be remediated. Organizations with low risk tolerance require immediate fixes, while those with higher tolerance may accept temporary risk with compensating controls. Risk tolerance is influenced by industry regulations, business impact, and organizational culture.",
429: "SCAP (Security Content Automation Protocol) automates vulnerability management through standardized security content and assessment tools. SCAP enables automated scanning, configuration checking, and compliance reporting. It includes CVE, CVSS, OVAL, and other standards for security automation.",
430: "Bug bounty programs invite external security researchers to find and responsibly disclose vulnerabilities in exchange for rewards. This crowdsourced approach leverages the global security community to identify security issues before malicious actors can exploit them. Popular platforms include HackerOne and Bugcrowd.",
431: "Geofencing creates virtual geographic boundaries that trigger automated actions when devices enter or exit defined areas. Organizations use geofencing to restrict access based on location and detect potential device theft. This location-based security control is common in mobile device management.",
432: "Permission restrictions limit what users can do with company records by implementing access controls based on the principle of least privilege. This reduces the risk of insider threats and unauthorized data access. Proper permission management is fundamental to data security and insider threat mitigation."
}

cnt = 0
for qn, e in exp.items():
    if qn in qm:
        qm[qn]['explanation'] = e
        cnt += 1
        print(f"✅ Q{qn}")

with open(qp, 'w', encoding='utf-8') as f:
    json.dump(list(qm.values()), f, indent=2, ensure_ascii=False)

print(f"\n✅ Batch 2: {cnt}/30 Explanations korrigiert")
print(f"💾 Backup: {bp}")

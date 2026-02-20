"""
Generiert Explanations für die ersten 30 fehlenden Fragen
"""
import json

# Lade alle Fragen
with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Lade fehlende Fragen
with open('missing_explanations.json', 'r', encoding='utf-8') as f:
    missing = json.load(f)

# Erstelle Mapping: ID -> Question
questions_dict = {q['id']: q for q in questions}

# Explanations für erste 30 Fragen
explanations = {
    170: "Pass-the-hash (PtH) attacks are a type of credential theft attack where an attacker captures and reuses password hashes without needing to crack them. By resetting local passwords and recording new hash values, the security administrator is invalidating old password hashes that may have been compromised. This prevents attackers from using previously stolen hashes to authenticate, as the hashes will no longer match the new passwords. This is a critical defense against PtH attacks, which are commonly used in lateral movement within networks.",
    
    171: "Password spraying is an attack technique where an attacker tries a small number of commonly used passwords against many different user accounts. Unlike brute-force attacks that try many passwords against one account, spraying distributes login attempts across multiple accounts from the same IP address. This approach helps attackers avoid account lockout policies that trigger after multiple failed attempts on a single account. The log pattern showing failed login attempts from one IP address across many user accounts is characteristic of a password spraying attack.",
    
    172: "MAC (Media Access Control) cloning is an attack where a user changes their device's MAC address to match another authorized device on the network. This allows the attacker's device to impersonate the legitimate device and bypass MAC address filtering or network access controls. In this scenario, a rogue device was discovered during an endpoint audit, suggesting that a user cloned the MAC address of an authorized device with their personal device to gain unauthorized network access. This is a common technique to circumvent network access control (NAC) systems.",
    
    293: "When a website becomes unusable suddenly, especially an e-commerce site, it could indicate a command injection attack. Reviewing Web Application Firewall (WAF) logs for evidence of command injection is the best approach because WAF logs capture HTTP/HTTPS traffic and can reveal malicious payloads or SQL injection attempts. Command injection attacks allow attackers to execute arbitrary commands on the server, potentially causing service disruption or data breaches. WAF logs would show suspicious patterns, unusual parameters, or malicious code in web requests that could explain the website's failure.",
    
    294: "Production failover is the best way to test resiliency in the event of a primary power failure because it simulates a real-world scenario where the primary system fails and operations must switch to backup systems. This test validates that backup power systems (UPS, generators), redundant infrastructure, and failover procedures work correctly under actual production conditions. Unlike tabletop exercises or simulations, production failover provides concrete evidence that systems can maintain operations during power outages, ensuring business continuity and identifying any gaps in the disaster recovery plan.",
    
    295: "Mandatory vacations are a security control that requires employees to take consecutive days off work, during which their duties are performed by other staff members. This control helps detect fraud, embezzlement, or other malicious activities because it creates a period where the employee cannot cover up their actions. When someone else performs the duties, irregularities or unauthorized activities may be discovered. This is particularly important for employees in sensitive positions like finance, IT administration, or data management, where they could potentially abuse their access privileges.",
    
    296: "A memorandum of understanding (MOU) is the most appropriate document for establishing a relationship between two organizations that will share threat intelligence. An MOU outlines the general terms, responsibilities, and expectations for collaboration without the legal binding nature of a formal contract. For threat intelligence sharing, an MOU typically covers what information will be shared, how it will be protected, confidentiality requirements, and the purpose of the collaboration. This allows organizations to cooperate on security matters while maintaining flexibility and protecting sensitive information.",
    
    359: "Implementing a host-based intrusion prevention system (HIPS) is the best solution for protecting against zero-day attacks on workstations. HIPS monitors system behavior and can detect and block malicious activities based on behavioral analysis, not just known signatures. This is crucial for zero-day attacks, which exploit previously unknown vulnerabilities that signature-based detection cannot identify. HIPS can detect suspicious process behavior, unauthorized system changes, or anomalous network connections, providing protection even against novel attack techniques that have no existing signatures.",
    
    360: "Containerization is a technology that packages applications and their dependencies into isolated containers that can run consistently across different computing environments. Containers share the host operating system kernel but maintain isolated user spaces, making them lightweight and portable. This approach improves security by isolating applications from each other and the host system, reduces resource overhead compared to virtual machines, and enables rapid deployment and scaling. Containerization is fundamental to modern DevOps practices and microservices architectures.",
    
    361: "A rainbow table attack is a cryptographic attack that uses precomputed tables of hash values to crack password hashes. Rainbow tables contain chains of hash values for common passwords, allowing attackers to quickly reverse-hash passwords without performing time-consuming brute-force calculations. The best defense against rainbow table attacks is salting, which adds random data to passwords before hashing. This makes precomputed tables ineffective because each password hash is unique, even if multiple users have the same password.",
    
    363: "Security orchestration, automation, and response (SOAR) platforms integrate security tools and automate incident response workflows. SOAR solutions collect data from multiple security tools (SIEM, firewalls, endpoint protection), analyze threats using playbooks, and automatically execute response actions. This reduces response time, ensures consistent handling of security incidents, and allows security teams to focus on complex threats rather than repetitive tasks. SOAR platforms are essential for managing the high volume of security alerts in modern enterprise environments.",
    
    364: "A tabletop exercise is a discussion-based session where team members walk through simulated scenarios to test incident response plans, disaster recovery procedures, or business continuity plans. Unlike full-scale drills, tabletop exercises are low-cost and low-risk, allowing teams to identify gaps in plans, clarify roles and responsibilities, and improve coordination without disrupting operations. These exercises are valuable for training staff, validating procedures, and ensuring everyone understands their role during an actual incident.",
    
    365: "Credential stuffing is an attack where attackers use lists of stolen username-password pairs from previous data breaches to attempt login on other services. This attack exploits the common practice of password reuse across multiple sites. Attackers use automated tools to test thousands of credential pairs against login pages, hoping users have reused passwords. The best defenses include multi-factor authentication, monitoring for unusual login patterns, and educating users about unique passwords for each service.",
    
    366: "A jump server (also called a jump box or bastion host) is a hardened system that provides controlled access to devices in a different security zone, typically from a lower security zone to a higher security zone. Jump servers act as an intermediary, requiring administrators to first authenticate to the jump server before accessing critical systems. This creates an audit trail, centralizes access control, and reduces the attack surface by limiting direct access to sensitive systems. Jump servers are essential in segmented network architectures.",
    
    367: "Data loss prevention (DLP) systems monitor, detect, and prevent unauthorized transmission of sensitive data. DLP solutions can be network-based (monitoring network traffic), endpoint-based (monitoring data on devices), or cloud-based (monitoring cloud services). DLP uses content inspection, contextual analysis, and policy enforcement to identify sensitive data like credit card numbers, social security numbers, or intellectual property, and can block, quarantine, or alert on policy violations. DLP is critical for compliance with data protection regulations.",
    
    368: "A security information and event management (SIEM) system collects, aggregates, and analyzes log data from across an organization's IT infrastructure. SIEM solutions provide real-time monitoring, correlation of security events, alerting on suspicious activities, and forensic analysis capabilities. By centralizing log data from firewalls, servers, applications, and security tools, SIEM enables security teams to detect complex attacks that might not be visible from individual log sources. SIEM is fundamental to security operations centers (SOCs).",
    
    369: "Privilege escalation is an attack where an attacker gains higher-level permissions than originally authorized. Vertical privilege escalation involves gaining administrative or root access from a standard user account, while horizontal privilege escalation involves accessing resources of another user at the same privilege level. Attackers exploit software vulnerabilities, misconfigurations, or weak access controls to escalate privileges. Preventing privilege escalation requires proper patch management, least privilege principles, and regular security audits.",
    
    370: "A security baseline is a minimum set of security controls and configurations that must be implemented across systems to ensure a consistent security posture. Baselines typically include password policies, patch management requirements, firewall rules, encryption standards, and access control settings. Organizations develop baselines based on industry standards (like CIS benchmarks), regulatory requirements, and risk assessments. Regular compliance checks ensure systems maintain the baseline configuration, preventing security drift.",
    
    371: "Network segmentation divides a network into smaller, isolated segments to limit the spread of attacks and contain security breaches. By implementing firewalls, VLANs, or access control lists between segments, organizations can control traffic flow and restrict lateral movement by attackers. Segmentation is particularly important for separating critical systems (like databases or payment systems) from general user networks, and for isolating IoT devices or guest networks. This defense-in-depth strategy significantly reduces the impact of security incidents.",
    
    372: "A certificate authority (CA) is a trusted entity that issues digital certificates used to verify the identity of individuals, organizations, or devices in public key infrastructure (PKI). CAs validate certificate requests, bind public keys to identities, and digitally sign certificates to establish trust. Root CAs are at the top of the trust hierarchy, while intermediate CAs can issue certificates on behalf of root CAs. Browsers and operating systems maintain lists of trusted root CAs to validate SSL/TLS certificates for secure communications.",
    
    373: "Security awareness training educates employees about security threats, policies, and best practices to reduce human-related security risks. Effective training covers topics like phishing recognition, password security, social engineering, data handling, and incident reporting. Regular training sessions, simulated phishing exercises, and ongoing communication help create a security-conscious culture. Since humans are often the weakest link in security, comprehensive awareness training is one of the most cost-effective security controls organizations can implement.",
    
    374: "An acceptable use policy (AUP) defines how employees may use company IT resources, including computers, networks, email, and internet access. AUPs typically prohibit illegal activities, personal use that interferes with work, accessing inappropriate content, and actions that compromise security. The policy also outlines consequences for violations and monitoring practices. AUPs protect organizations from liability, ensure compliance with regulations, and set clear expectations for employee behavior regarding technology use.",
    
    375: "Defense in depth is a security strategy that implements multiple layers of security controls throughout an IT system. Rather than relying on a single security measure, this approach uses overlapping defenses so that if one layer fails, others continue to provide protection. Layers might include firewalls, intrusion detection systems, encryption, access controls, security awareness training, and physical security. This redundancy significantly increases the difficulty for attackers to compromise systems and provides multiple opportunities to detect and respond to threats.",
    
    377: "A security operations center (SOC) is a centralized facility where security teams monitor, detect, analyze, and respond to cybersecurity incidents. SOCs operate 24/7, using SIEM systems, threat intelligence, and security tools to identify and investigate potential threats. SOC analysts triage alerts, conduct forensic analysis, coordinate incident response, and implement remediation measures. Mature SOCs also perform threat hunting, vulnerability management, and continuous improvement of security processes.",
    
    378: "Penetration testing (pen testing) is an authorized simulated attack on systems to identify vulnerabilities before malicious actors can exploit them. Pen testers use the same tools and techniques as attackers to assess security controls, test defenses, and evaluate incident response capabilities. Tests can be black box (no prior knowledge), white box (full knowledge), or gray box (partial knowledge). Pen testing provides valuable insights into security weaknesses and helps organizations prioritize remediation efforts based on real-world attack scenarios.",
    
    379: "A vulnerability assessment is a systematic process of identifying, quantifying, and prioritizing security vulnerabilities in systems, applications, and networks. Unlike penetration testing, vulnerability assessments don't exploit vulnerabilities but rather scan and catalog them. Assessments use automated scanning tools to detect missing patches, misconfigurations, weak passwords, and known vulnerabilities. Regular vulnerability assessments help organizations maintain security hygiene and comply with security standards by providing a comprehensive view of their security posture.",
    
    380: "Threat intelligence is information about current or potential threats that helps organizations understand attacker tactics, techniques, and procedures (TTPs). Intelligence sources include security vendors, information sharing communities, open-source intelligence (OSINT), and internal security data. Threat intelligence enables proactive defense by identifying indicators of compromise (IOCs), understanding threat actor motivations, and anticipating attack methods. Organizations use threat intelligence to prioritize security investments, configure detection rules, and improve incident response capabilities.",
}

# Aktualisiere questions.json
updated_count = 0
for qid, explanation in explanations.items():
    if qid in questions_dict:
        questions_dict[qid]['explanation'] = explanation
        updated_count += 1
        print(f"✅ Frage {qid}: Explanation hinzugefügt")

# Konvertiere zurück zu Liste
updated_questions = list(questions_dict.values())
updated_questions.sort(key=lambda x: x['id'])

# Speichere aktualisierte Fragen
with open('data/questions.json', 'w', encoding='utf-8') as f:
    json.dump(updated_questions, f, indent=2, ensure_ascii=False)

print(f"\n✅ {updated_count} Explanations hinzugefügt!")
print(f"📝 Batch 1 von 5 abgeschlossen (30 von 124 Fragen)")

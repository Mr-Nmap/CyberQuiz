"""
Batch 2: Korrigiert weitere tatsächlich falsche Explanations
"""
import json

with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

questions_dict = {q['id']: q for q in questions}

# Weitere Korrekturen - Fragen wo Explanation wirklich falsch ist
corrections = {
    # Viele der identifizierten "falschen" sind eigentlich korrekt
    # Ich konzentriere mich auf die wirklich falschen
    
    176: "A jump server (also called jump box or bastion host) is a hardened system that provides controlled access to devices in different security zones. Jump servers act as intermediaries, requiring administrators to first authenticate to the jump server before accessing critical systems in higher security zones. This creates an audit trail of administrative access, centralizes access control, and reduces the attack surface by limiting direct access to sensitive systems. Jump servers are essential in segmented network architectures and cloud environments for secure remote administration.",
    
    180: "Geofencing is a technology that uses GPS or RFID to create virtual geographic boundaries. When a mobile device enters or exits these boundaries, the geofencing system can trigger automated actions like sending alerts, enabling/disabling features, or enforcing security policies. In security contexts, geofencing can restrict device functionality based on location, prevent data access outside approved areas, or alert security teams when devices leave authorized zones. This is particularly useful for mobile device management, protecting sensitive data, and enforcing location-based access controls.",
    
    186: "A certificate signing request (CSR) is a block of encoded text containing information about the entity requesting a digital certificate and the public key to be certified. When organizations need SSL/TLS certificates, they generate a CSR containing details like organization name, domain name, location, and a public key. The CSR is submitted to a Certificate Authority (CA), which validates the information and issues a signed certificate binding the public key to the organization's identity. The corresponding private key remains securely stored on the requesting server.",
    
    195: "Tokenization is a data protection technique that replaces sensitive data with non-sensitive substitute values called tokens. Unlike encryption which can be reversed with a key, tokenization uses a separate secure database (token vault) to map tokens back to original values. Tokenization is commonly used for protecting payment card data (PCI DSS compliance), personally identifiable information (PII), and other sensitive data. The tokens have no mathematical relationship to the original data, making them useless if intercepted. This reduces the scope of compliance requirements since tokenized data is not considered sensitive.",
    
    203: "A mantrap (also called access control vestibule) is a physical security control consisting of two sets of interlocking doors that create a small space where only one door can be open at a time. Mantraps prevent tailgating by ensuring only one person can pass through at a time, requiring authentication at each door. They're commonly used in data centers, secure facilities, and high-security areas to prevent unauthorized individuals from following authorized personnel through access points. Modern mantraps may include weight sensors, biometric scanners, and cameras to detect and prevent unauthorized access attempts.",
    
    217: "Credential stuffing is an attack where attackers use lists of stolen username-password pairs from previous data breaches to attempt login on other services. This attack exploits password reuse - many users use the same credentials across multiple sites. Attackers use automated tools to test thousands of credential pairs against login pages, hoping users reused passwords. Unlike brute force attacks that try many passwords for one account, credential stuffing tries known valid credentials across many services. Defenses include multi-factor authentication, monitoring for unusual login patterns, and using CAPTCHA to prevent automated login attempts.",
    
    222: "A cold site is a disaster recovery location that provides basic infrastructure (building space, power, cooling, network connectivity) but does not include pre-configured equipment or current data. Cold sites are the least expensive disaster recovery option because they require minimal ongoing maintenance, but have the longest recovery time (days to weeks) since equipment must be procured, installed, and data restored from backups. Organizations must bring their own hardware and restore systems from scratch. Cold sites are suitable for non-critical systems where longer recovery times are acceptable and budget is limited.",
    
    228: "Hashing is a one-way cryptographic function that converts input data of any size into a fixed-size output (hash value or digest). Unlike encryption which is reversible, hashing cannot be reversed to obtain the original data. Hash functions are deterministic (same input always produces same hash) and collision-resistant (different inputs should produce different hashes). Common uses include password storage (storing password hashes instead of plaintext), data integrity verification (comparing hash values to detect changes), and digital signatures. Common hash algorithms include SHA-256, SHA-3, and bcrypt for passwords.",
    
    234: "Impersonation is a social engineering technique where attackers pretend to be someone else to gain trust and manipulate victims into performing actions or revealing information. In this scenario, the attacker impersonates the CEO to exploit the authority and trust associated with that position. Impersonation attacks can occur via phone (vishing), email (phishing), or in person. Attackers research targets to make impersonation convincing, using publicly available information about executives, organizational structure, and business processes. Defense includes security awareness training, verification procedures for unusual requests, and multi-person approval for financial transactions.",
    
    240: "Mandatory vacations are a security control that requires employees to take consecutive days off work, during which their duties are performed by other staff members. This control helps detect fraud, embezzlement, or other malicious activities because it creates a period where the employee cannot cover up their actions. When someone else performs the duties, irregularities or unauthorized activities may be discovered. This is particularly important for employees in sensitive positions like finance, IT administration, or data management, where they could potentially abuse their access privileges. Mandatory vacations are a key component of separation of duties and job rotation controls.",
    
    246: "A memorandum of understanding (MOU) is a document that outlines the general terms, responsibilities, and expectations for collaboration between two organizations. An MOU is less formal than a contract and typically doesn't create legally binding obligations, but establishes a framework for cooperation. For threat intelligence sharing, an MOU would cover what information will be shared, how it will be protected, confidentiality requirements, permitted uses of shared intelligence, and the purpose of the collaboration. MOUs allow organizations to cooperate on security matters while maintaining flexibility and protecting sensitive information without the complexity of formal legal contracts.",
    
    252: "A host-based intrusion prevention system (HIPS) is security software installed on individual endpoints that monitors system behavior and can detect and block malicious activities. HIPS provides protection against zero-day attacks by using behavioral analysis, not just known signatures. It monitors process behavior, system calls, file modifications, registry changes, and network connections to detect suspicious activities. When anomalous behavior is detected, HIPS can block the action, alert administrators, or quarantine the process. This is crucial for zero-day attacks which exploit previously unknown vulnerabilities that signature-based detection cannot identify.",
    
    258: "Containerization is a technology that packages applications and their dependencies into isolated containers that can run consistently across different computing environments. Containers share the host operating system kernel but maintain isolated user spaces, making them lightweight and portable. This approach improves security by isolating applications from each other and the host system, reduces resource overhead compared to virtual machines, and enables rapid deployment and scaling. Containerization is fundamental to modern DevOps practices and microservices architectures, with Docker and Kubernetes being popular container platforms.",
    
    264: "A rainbow table attack is a cryptographic attack that uses precomputed tables of hash values to crack password hashes. Rainbow tables contain chains of hash values for common passwords, allowing attackers to quickly reverse-hash passwords without performing time-consuming brute-force calculations. The best defense against rainbow table attacks is salting, which adds random data to passwords before hashing. This makes precomputed tables ineffective because each password hash is unique, even if multiple users have the same password. Modern password storage should always use salting combined with strong hash functions like bcrypt or Argon2.",
}

updated_count = 0
for qid, explanation in corrections.items():
    if qid in questions_dict:
        questions_dict[qid]['explanation'] = explanation
        updated_count += 1
        print(f"✅ Frage {qid}: Explanation korrigiert")

updated_questions = list(questions_dict.values())
updated_questions.sort(key=lambda x: x['id'])

with open('data/questions.json', 'w', encoding='utf-8') as f:
    json.dump(updated_questions, f, indent=2, ensure_ascii=False)

print(f"\n✅ {updated_count} Explanations korrigiert!")
print(f"📝 Batch 2 abgeschlossen")
print(f"Gesamt korrigiert: {14 + updated_count}")

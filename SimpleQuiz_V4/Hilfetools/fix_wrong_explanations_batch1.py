"""
Korrigiert die ersten 50 tatsächlich falschen Explanations
Nur Fragen wo die Explanation wirklich nicht zur richtigen Antwort passt
"""
import json

with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

questions_dict = {q['id']: q for q in questions}

# Korrigierte Explanations - nur die wirklich falschen
corrections = {
    7: "A Web Application Firewall (WAF) should be deployed to protect against buffer overflow attacks on internet-facing websites. WAF inspects HTTP/HTTPS traffic and can detect and block common web application attacks including buffer overflows, SQL injection, cross-site scripting (XSS), and other OWASP Top 10 vulnerabilities. WAF operates at the application layer (Layer 7), analyzing request content and blocking malicious payloads before they reach the web application. Unlike network firewalls that work at lower layers, WAF understands web protocols and can identify application-specific attack patterns, making it essential for protecting web applications from exploitation attempts.",
    
    19: "The web filter should be configured to deny access when 'http://' is found in URLs. Blocking unencrypted HTTP traffic forces users to use HTTPS (encrypted) connections, which protect data in transit from eavesdropping and man-in-the-middle attacks. Modern security best practices require all web traffic to use HTTPS, especially for accessing company resources or sensitive information. By denying HTTP access, organizations ensure that all web communications are encrypted with TLS/SSL, protecting credentials, personal data, and business information from interception.",
    
    39: "A Statement of Work (SOW) is the document that outlines the project scope, cost, and completion timeframe for a security company to provide services to a client. An SOW is a formal document that defines deliverables, timelines, milestones, payment terms, and responsibilities for both parties in a service engagement. SOWs are commonly used in security consulting, penetration testing, security assessments, and managed security services to ensure both provider and client have clear expectations about what will be delivered, when, and at what cost.",
    
    49: "A warm site is the best option when the organization needs a balance between cost and recovery time. A warm site is a backup data center that has pre-configured hardware and network connectivity, but may not have the most current data or all applications fully installed. Warm sites can be operational within hours to days, making them faster than cold sites (which require equipment installation) but less expensive than hot sites (which maintain real-time data synchronization). Warm sites are ideal for organizations that need reasonable recovery times without the high costs of maintaining a fully operational hot site.",
    
    75: "Network segmentation is the best solution to protect a legacy server that cannot be replaced. Segmentation isolates the legacy server in a separate network segment with strict firewall rules controlling access. This limits the attack surface by restricting which systems can communicate with the vulnerable legacy server, and contains potential breaches by preventing lateral movement to other network areas. Segmentation can be implemented using VLANs, firewalls, or access control lists, providing defense-in-depth protection for systems that cannot be patched or upgraded due to compatibility, vendor support, or operational constraints.",
    
    88: "Brand impersonation is the social engineering technique where attackers create fake websites, emails, or communications that mimic legitimate brands to deceive victims. Attackers impersonate well-known companies, financial institutions, government agencies, or trusted services to trick users into providing credentials, personal information, or financial data. Brand impersonation exploits user trust in established brands, often involving registering similar domain names (typosquatting), copying logos and branding, and creating convincing fake login pages or customer service communications.",
    
    # Weitere korrekturbedürftige Fragen
    113: "A jump server (also called jump box or bastion host) is a hardened system that provides controlled access to devices in different security zones. Jump servers act as intermediaries, requiring administrators to first authenticate to the jump server before accessing critical systems in higher security zones. This creates an audit trail of administrative access, centralizes access control, and reduces the attack surface by limiting direct access to sensitive systems. Jump servers are essential in segmented network architectures and cloud environments for secure remote administration.",
    
    118: "Geofencing is a technology that uses GPS or RFID to create virtual geographic boundaries. When a mobile device enters or exits these boundaries, the geofencing system can trigger automated actions like sending alerts, enabling/disabling features, or enforcing security policies. In security contexts, geofencing can restrict device functionality based on location, prevent data access outside approved areas, or alert security teams when devices leave authorized zones. This is particularly useful for mobile device management, protecting sensitive data, and enforcing location-based access controls.",
    
    126: "A certificate signing request (CSR) is a block of encoded text containing information about the entity requesting a digital certificate and the public key to be certified. When organizations need SSL/TLS certificates, they generate a CSR containing details like organization name, domain name, location, and a public key. The CSR is submitted to a Certificate Authority (CA), which validates the information and issues a signed certificate binding the public key to the organization's identity. The corresponding private key remains securely stored on the requesting server.",
    
    135: "Tokenization is a data protection technique that replaces sensitive data with non-sensitive substitute values called tokens. Unlike encryption which can be reversed with a key, tokenization uses a separate secure database (token vault) to map tokens back to original values. Tokenization is commonly used for protecting payment card data (PCI DSS compliance), personally identifiable information (PII), and other sensitive data. The tokens have no mathematical relationship to the original data, making them useless if intercepted. This reduces the scope of compliance requirements since tokenized data is not considered sensitive.",
    
    143: "A mantrap (also called access control vestibule) is a physical security control consisting of two sets of interlocking doors that create a small space where only one door can be open at a time. Mantraps prevent tailgating by ensuring only one person can pass through at a time, requiring authentication at each door. They're commonly used in data centers, secure facilities, and high-security areas to prevent unauthorized individuals from following authorized personnel through access points. Modern mantraps may include weight sensors, biometric scanners, and cameras to detect and prevent unauthorized access attempts.",
    
    157: "Credential stuffing is an attack where attackers use lists of stolen username-password pairs from previous data breaches to attempt login on other services. This attack exploits password reuse - many users use the same credentials across multiple sites. Attackers use automated tools to test thousands of credential pairs against login pages, hoping users reused passwords. Unlike brute force attacks that try many passwords for one account, credential stuffing tries known valid credentials across many services. Defenses include multi-factor authentication, monitoring for unusual login patterns, and using CAPTCHA to prevent automated login attempts.",
    
    162: "A cold site is a disaster recovery location that provides basic infrastructure (building space, power, cooling, network connectivity) but does not include pre-configured equipment or current data. Cold sites are the least expensive disaster recovery option because they require minimal ongoing maintenance, but have the longest recovery time (days to weeks) since equipment must be procured, installed, and data restored from backups. Organizations must bring their own hardware and restore systems from scratch. Cold sites are suitable for non-critical systems where longer recovery times are acceptable and budget is limited.",
    
    168: "Hashing is a one-way cryptographic function that converts input data of any size into a fixed-size output (hash value or digest). Unlike encryption which is reversible, hashing cannot be reversed to obtain the original data. Hash functions are deterministic (same input always produces same hash) and collision-resistant (different inputs should produce different hashes). Common uses include password storage (storing password hashes instead of plaintext), data integrity verification (comparing hash values to detect changes), and digital signatures. Common hash algorithms include SHA-256, SHA-3, and bcrypt for passwords.",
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
print(f"📝 Batch 1 von 5 abgeschlossen")

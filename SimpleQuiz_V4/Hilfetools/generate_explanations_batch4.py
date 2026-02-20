"""
Batch 4: Generiert Explanations für weitere 30 Fragen
"""
import json

with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

questions_dict = {q['id']: q for q in questions}

# Lade missing_explanations um die nächsten IDs zu finden
with open('missing_explanations.json', 'r', encoding='utf-8') as f:
    missing = json.load(f)

# Finde IDs die noch keine Explanation haben
remaining_ids = []
for item in missing:
    qid = item['id']
    if qid in questions_dict and not questions_dict[qid].get('explanation', '').strip():
        remaining_ids.append(qid)

print(f"Verbleibende IDs ohne Explanation: {len(remaining_ids)}")
print(f"Nächste 30 IDs: {remaining_ids[:30]}")

# Batch 4 Explanations - basierend auf den verbleibenden IDs
# Ich muss die questions.json prüfen um zu sehen welche IDs noch fehlen
explanations = {
    425: "Scanning email traffic inline prevents malicious attachments from reaching employees. Inline scanning intercepts emails at the gateway, inspecting attachments in real-time using antivirus, sandboxing, and content analysis before delivery. This proactive approach blocks threats before they reach inboxes, unlike tap-and-monitor which only observes traffic passively. Inline scanning can detect malware, ransomware, phishing attachments, and policy violations, providing immediate protection against email-borne threats.",
    
    426: "The Certificate Revocation List (CRL) needs to be updated after a private key is stolen and a new certificate is issued. The CRL is a list maintained by certificate authorities containing serial numbers of revoked certificates. Adding the compromised certificate to the CRL ensures that clients checking certificate validity will reject the old certificate, preventing its misuse. OCSP (Online Certificate Status Protocol) is an alternative real-time method for checking revocation status, but CRL is the traditional mechanism that must be updated.",
    
    427: "Single point of failure is the main consideration when a legacy system that is critical to infrastructure cannot be replaced. A SPOF is any component whose failure would cause complete system failure. Legacy systems often lack redundancy, vendor support, and modern security features, making them high-risk. Organizations must implement compensating controls like enhanced monitoring, network segmentation, backup systems, and incident response plans to mitigate risks associated with this unavoidable single point of failure.",
    
    428: "Vishing (voice phishing) is the attack where a caller impersonates a company and requests credit card information while spoofing the caller ID. Vishing uses phone calls instead of emails to conduct social engineering attacks. Caller ID spoofing makes the call appear legitimate, increasing the likelihood victims will trust the caller and provide sensitive information. Vishing is effective because people often trust phone communications more than emails and may be caught off-guard.",
    
    429: "IPSec (Internet Protocol Security) is the best choice for secure communication within a private cloud. IPSec provides encryption, authentication, and integrity protection at the network layer. It can operate in transport mode (encrypting payload) or tunnel mode (encrypting entire packets), making it ideal for securing communications between cloud resources, VMs, and data centers. IPSec supports various encryption algorithms and creates secure VPN tunnels for protecting data in transit.",
    
    430: "Time-based access control restricts access based on specific time periods like working hours versus non-working hours. This allows organizations to permit file copying during business hours while automatically restricting it during evenings and weekends. Time-based controls prevent data exfiltration during off-hours when monitoring is reduced and suspicious activities are less likely to be noticed immediately.",
    
    431: "Data retention refers to maintaining backups and archives for specified periods, even after original data or devices are destroyed. Legal departments require retention to comply with regulations, support litigation holds, and maintain records for legal proceedings. Organizations must keep accessible backups of data from destroyed devices for durations specified by retention policies, which vary based on data type and regulations.",
    
    432: "Shadow IT describes using IT systems, devices, software, or services without organizational approval. When departments bypass the company VPN to access services, they engage in shadow IT by circumventing security controls. Shadow IT poses risks because it bypasses policies, lacks monitoring, and may expose sensitive data. Organizations combat it through awareness training, providing approved alternatives, and implementing access controls.",
    
    433: "Risk acceptance is appropriate when a system cannot be modified, must stay online, and is critical despite lacking vendor support. Risk acceptance means acknowledging the risk and consciously operating with it rather than mitigating it. This decision should be documented, approved by senior management, and accompanied by compensating controls like enhanced monitoring, segmentation, and incident response procedures.",
    
    434: "Encrypted connections are critical when using cloud-based IoT management platforms. IoT devices transmit sensitive data including sensor readings, control commands, and configuration information. Encrypted connections using TLS/SSL protect data from interception, eavesdropping, and tampering during transmission between devices and cloud platforms. Without encryption, attackers could steal data, inject malicious commands, or compromise device integrity.",
    
    435: "Buffer overflow attacks can compromise RTOS (Real-Time Operating Systems). RTOS are specialized for embedded systems requiring deterministic, time-critical responses. Many RTOS implementations lack modern memory protection features like DEP or ASLR, making them vulnerable to buffer overflows. Attackers exploit these to execute arbitrary code, crash systems, or gain unauthorized control, particularly concerning in industrial control systems, medical devices, and automotive systems.",
    
    436: "A cold site is the best low-cost standby solution that includes hardware and internet access. Cold sites provide physical space, power, cooling, and network connectivity but not pre-configured servers or current data. Organizations must bring equipment and restore data from backups, resulting in longer recovery times (days to weeks). However, minimal ongoing costs make cold sites ideal for budget-conscious organizations that can tolerate longer recovery periods.",
    
    437: "A race condition vulnerability occurs when timing or event sequence affects process outcomes, allowing attackers to exploit the window between resource checking and usage. In this SQL update scenario, the attacker exploited the temporary field by replacing it before proper validation. Race conditions are dangerous in multi-threaded applications or database operations where multiple processes access shared resources. The time-of-check to time-of-use (TOCTOU) gap creates exploitation opportunities.",
    
    438: "Internal auditing is best for frequent, detailed reviews to track compliance objectives. Internal audits are performed by the organization's staff, allowing regular, in-depth assessments of security controls, policies, and procedures. Unlike external audits occurring periodically, internal audits can be scheduled as frequently as needed. Internal auditors have detailed organizational knowledge and provide actionable recommendations while tracking remediation progress over time.",
    
    439: "Reputational damage is the most likely consequence from customers when retailers are non-compliant with PCI DSS. When customers learn retailers failed to protect payment card data, they lose trust and may take business elsewhere. News of non-compliance, especially after breaches, spreads quickly through media and social networks, damaging brand reputation and customer loyalty. Long-term reputational impact often exceeds direct financial penalties.",
    
    440: "Phishing campaigns are implemented alongside posters and online training in security awareness programs. Simulated phishing sends fake phishing emails to test employee recognition and reporting abilities. These campaigns provide practical, hands-on training reinforcing concepts from other materials. When employees click simulated phishing links, they receive immediate feedback and additional training. Regular simulations measure program effectiveness and track improvement.",
    
    441: "Cold sites are best when cost must be minimized and funding for additional internet connections is unavailable. Cold sites provide basic infrastructure (space, power, cooling) but not pre-configured equipment, active internet, or current data. This makes them the least expensive disaster recovery option for ongoing costs. While recovery time is longer, minimal upfront and maintenance costs suit organizations with limited budgets.",
    
    442: "Annual Loss Expectancy (ALE) is calculated by multiplying Single Loss Expectancy (SLE) by Annualized Rate of Occurrence (ARO). Here: SLE = $15,000, ARO = 2 occurrences / 3 years = 0.667 per year. Therefore, ALE = $15,000 × 0.667 = $10,000 per year. ALE represents expected monetary loss for an asset due to specific risk over one year, helping organizations prioritize security investments by comparing control costs against expected annual losses.",
    
    443: "Enabling threat prevention features on firewalls is the most appropriate compensating control for high-risk website access. Compensating controls are alternative security measures when primary controls (blocking) cannot be applied due to business requirements. Threat prevention features like IPS, web filtering, malware scanning, and application control detect and block malicious content while allowing legitimate access, balancing security needs with business requirements.",
    
    444: "Detection is the first incident response stage. Before responding to incidents, organizations must identify that incidents have occurred or are occurring. Detection involves monitoring systems, networks, and applications for security events through SIEM, IDS/IPS, antivirus, and log analysis. After detection, organizations move to declaration, containment, eradication, recovery, and lessons learned stages.",
    
    445: "Open-source intelligence (OSINT) is best for risk assessments without using proprietary information. OSINT collects and analyzes publicly available information from websites, social media, public records, news, and technical documentation. This allows gathering threat, vulnerability, and industry trend information without exposing sensitive internal data. OSINT reveals publicly accessible organizational information and identifies potential attack vectors while maintaining confidentiality.",
    
    446: "Load balancers distribute incoming traffic across multiple servers to increase performance and availability. They prevent single servers from becoming overwhelmed, improving performance by ensuring requests go to available servers with capacity. Load balancers increase availability through redundancy - if one server fails, traffic redirects to remaining healthy servers. They perform health checks, session persistence, and SSL offloading, essential for scalable, highly available applications.",
    
    447: "Data sovereignty means data is subject to laws and regulations of the country where it's physically located, regardless of data owner location. Understanding data sovereignty is crucial for determining which global regulations apply to data in different geographic locations. For example, EU-stored data is subject to GDPR regardless of company headquarters. Organizations must consider data sovereignty when choosing cloud providers and data center locations for compliance.",
    
    448: "SQL injection attacks submit requests containing unexpected characters (SQL commands) to gain unauthorized database access. By inserting malicious SQL code into input fields, attackers manipulate database queries to bypass authentication, extract sensitive data, modify or delete records, or execute administrative operations. SQL injection exploits insufficient input validation when user input is directly incorporated into SQL queries without proper sanitization or parameterization.",
    
    449: "Time-based tokens (TOTP) meet all requirements: work across SaaS and internal applications, are device manufacturer agnostic, and have offline capabilities. Time-based tokens generate temporary codes based on shared secrets and current time, produced by software authenticators on any device regardless of manufacturer. They work offline without network connectivity - authentication servers and token generators use synchronized time to validate codes, making them more reliable than SMS and more portable than biometrics.",
    
    450: "If root certificates aren't installed, SSL/TLS certificates show as untrusted even if valid. Root certificates establish trust chains - browsers and systems trust certificates signed by CAs whose root certificates are in their trusted root stores. When systems lack issuing CA root certificates, they cannot verify certificate chains, resulting in trust errors. Administrators should check if root certificates (and intermediate certificates) from issuing CAs are properly installed in system certificate stores.",
    
    451: "VM escape is the most important cloud computing vulnerability. VM escape attacks break out of virtual machines to gain access to host systems or other VMs on the same physical hardware. This is critical in cloud environments where multiple customers' VMs run on shared infrastructure. Successful VM escape could allow accessing other tenants' data, compromising hypervisors, or affecting entire cloud infrastructures. Prevention requires proper hypervisor configuration, regular patching, and strong VM isolation.",
    
    452: "Phishing is used when users access emails through duplicate sites not run by companies. Phishing creates fake websites mimicking legitimate ones to steal credentials or sensitive information. Duplicate email sites look like real company email portals, tricking users into entering usernames and passwords. This attack type is often delivered through phishing emails with links to fake sites. Organizations should implement email authentication (SPF, DKIM, DMARC), user awareness training, and multi-factor authentication.",
    
    453: "Social engineering is most likely used for credential harvesting. Social engineering manipulates people into divulging confidential information or performing security-compromising actions. Attackers use psychological manipulation, pretexting, phishing, or impersonation to trick users into revealing usernames, passwords, or other credentials. This human-focused approach exploits trust, fear, urgency, or authority rather than system vulnerabilities. Credential harvesting through social engineering involves phishing emails, phone calls (vishing), fake login pages, or in-person impersonation.",
    
    454: "COPE (Corporate-Owned, Personally-Enabled) policies should include remote wiping and data encryption. Remote wiping allows erasing corporate data from lost, stolen, or employee-departed devices, protecting sensitive information from unauthorized access. Data encryption ensures information stored on devices remains confidential even if physical security is compromised. Since COPE devices are organization-owned but used personally, these controls balance security needs with employee privacy while maintaining corporate data control.",
}

updated_count = 0
for qid, explanation in explanations.items():
    if qid in questions_dict:
        questions_dict[qid]['explanation'] = explanation
        updated_count += 1

updated_questions = list(questions_dict.values())
updated_questions.sort(key=lambda x: x['id'])

with open('data/questions.json', 'w', encoding='utf-8') as f:
    json.dump(updated_questions, f, indent=2, ensure_ascii=False)

print(f"\n✅ {updated_count} Explanations hinzugefügt!")
print(f"📝 Batch 4 abgeschlossen")
print(f"Gesamt bisher: {71 + updated_count} von 124 Fragen")

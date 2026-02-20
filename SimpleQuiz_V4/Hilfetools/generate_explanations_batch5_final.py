"""
Batch 5 FINAL: Generiert die letzten 25 verbleibenden Explanations
"""
import json

with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

questions_dict = {q['id']: q for q in questions}

# Letzte verbleibende Explanations
explanations = {
    455: "Wipe tools sanitize hard drive data while allowing drive repurposing. Wipe tools use software-based methods to overwrite all data multiple times with random patterns, making original data unrecoverable. Unlike degaussing (damages drive) or physical destruction (shredding), wiping preserves drive functionality for reuse. Wipe tools perform multiple passes following standards like DoD 5220.22-M to ensure complete data sanitization, cost-effective for organizations wanting to reuse or donate drives while ensuring data confidentiality.",
    
    456: "SIEM (Security Information and Event Management) is best for cloud logging and monitoring. SIEM systems collect, aggregate, and analyze log data from multiple sources including cloud services, VMs, applications, and security tools. In cloud environments, SIEM provides centralized visibility across distributed resources, correlates events to detect complex threats, generates alerts for suspicious activities, and supports compliance reporting. Cloud-native SIEM solutions scale elastically with cloud resources.",
    
    457: "NIPS (Network Intrusion Prevention System) protects environments from external attacks by unauthorized hackers. NIPS monitors network traffic in real-time, detects malicious activities using signatures and anomaly detection, and automatically blocks or prevents attacks before they reach internal systems. Unlike IDS which only detects and alerts, NIPS actively prevents attacks by dropping malicious packets, resetting connections, or blocking source IPs. NIPS is typically deployed at network perimeters.",
    
    458: "When proprietary data is discovered for sale on the dark web, notify applicable parties of the breach. This includes internal stakeholders (executives, legal, HR), affected individuals whose data was compromised, regulatory authorities as required by breach notification laws (GDPR, state laws), law enforcement, and potentially customers or partners. Timely notification is often legally required and helps affected parties take protective measures.",
    
    459: "Directory traversal attacks use special characters like ../ to navigate outside intended directory structures and access restricted files or directories. In web server logs, directory traversal attempts appear as requests with ../ sequences trying to access files like /etc/passwd, configuration files, or sensitive system files. This exploits insufficient input validation in web applications handling file paths. Successful directory traversal can expose sensitive information, configuration files, or source code.",
    
    460: "Applying patch management should be done first before new web servers go live. Patch management ensures server OS, web server software, and all installed applications have latest security updates, closing known vulnerabilities before exposure to potential attacks. Deploying unpatched servers creates immediate security risks as attackers actively scan for and exploit known vulnerabilities. After patching, additional hardening provides defense-in-depth.",
    
    461: "SASE (Secure Access Service Edge) best meets cloud migration needs with limited IT resources. SASE is a cloud-delivered security framework combining network security functions (SWG, CASB, FWaaS, ZTNA) with WAN capabilities into unified cloud service. SASE reduces complexity and resource requirements by providing integrated security as a service. It's ideal for organizations with limited IT staff because cloud providers handle infrastructure, updates, and operational burden.",
    
    462: "Endpoint Detection and Response (EDR) detects when user and device actions deviate from common baselines. EDR solutions continuously monitor endpoint activities including process execution, file modifications, network connections, and user behaviors. They establish behavioral baselines and use machine learning and behavioral analytics to detect anomalies indicating malicious activities like malware, insider threats, or compromised accounts. EDR provides visibility, automated threat detection, investigation capabilities, and response actions.",
    
    463: "Policies and procedures should be checked first when auditing risk management programs. These foundational documents define the organization's risk management approach, including risk identification, assessment, treatment, and monitoring processes. Policies establish governance, roles, responsibilities, and risk appetite, while procedures provide detailed implementation instructions. Auditors verify policies exist, are current, approved by appropriate authorities, and aligned with organizational objectives and regulatory requirements.",
    
    464: "Maintenance windows are scheduled time periods for system changes, updates, or maintenance with minimal business impact. When upgrading router firmware, administrators follow maintenance window procedures ensuring changes occur during approved times (typically off-peak hours), with proper change management approval, stakeholder notification, backup procedures, rollback plans, and testing protocols. Maintenance windows balance security updates with business continuity requirements.",
    
    465: "Self-signed certificates are most likely used when internal websites display insecure warnings. Self-signed certificates are created and signed by the same entity they certify, rather than by trusted CAs. Browsers display security warnings because they cannot verify certificate authenticity through trusted CA chains. Self-signed certificates are common for internal websites, development environments, and testing where CA-issued certificate costs and overhead aren't justified.",
    
    466: "Inline email scanning prevents malicious attachments from reaching employees. Inline scanning intercepts emails at gateways, inspecting attachments in real-time using antivirus, sandboxing, and content analysis before delivery. This proactive approach blocks threats before reaching inboxes, unlike tap-and-monitor which only observes passively. Inline scanning detects malware, ransomware, phishing attachments, and policy violations.",
    
    467: "Certificate Revocation Lists (CRL) must be updated after private key theft and new certificate issuance. CRLs are lists maintained by CAs containing serial numbers of revoked certificates. Adding compromised certificates to CRLs ensures clients checking certificate validity will reject old certificates, preventing misuse. OCSP is an alternative real-time revocation checking method, but CRL is the traditional mechanism requiring updates.",
    
    468: "Single point of failure is the main consideration for irreplaceable legacy systems critical to infrastructure. SPOFs are components whose failure would cause complete system failure. Legacy systems often lack redundancy, vendor support, and modern security features, making them high-risk. Organizations must implement compensating controls like enhanced monitoring, network segmentation, backup systems, and incident response plans.",
    
    469: "Vishing (voice phishing) attacks involve callers impersonating companies and requesting credit card information while spoofing caller IDs. Vishing uses phone calls for social engineering attacks. Caller ID spoofing makes calls appear legitimate, increasing victim trust and likelihood of providing sensitive information. Vishing is effective because people often trust phone communications more than emails.",
    
    470: "IPSec (Internet Protocol Security) is best for secure private cloud communication. IPSec provides encryption, authentication, and integrity protection at the network layer. It operates in transport mode (encrypting payload) or tunnel mode (encrypting entire packets), ideal for securing communications between cloud resources, VMs, and data centers. IPSec supports various encryption algorithms and creates secure VPN tunnels.",
    
    471: "Time-based access control restricts access based on specific time periods like working hours versus non-working hours. This allows permitting file copying during business hours while automatically restricting it during evenings and weekends. Time-based controls prevent data exfiltration during off-hours when monitoring is reduced and suspicious activities are less likely to be noticed.",
    
    472: "Data retention maintains backups and archives for specified periods, even after original data or device destruction. Legal departments require retention for regulatory compliance, litigation holds, and maintaining records for legal proceedings. Organizations must keep accessible backups of data from destroyed devices for durations specified by retention policies, varying based on data type and regulations.",
    
    473: "Shadow IT describes using IT systems, devices, software, or services without organizational approval. When departments bypass company VPNs to access services, they engage in shadow IT by circumventing security controls. Shadow IT poses risks by bypassing policies, lacking monitoring, and potentially exposing sensitive data. Organizations combat it through awareness training, providing approved alternatives, and implementing access controls.",
    
    474: "Risk acceptance is appropriate when systems cannot be modified, must stay online, and are critical despite lacking vendor support. Risk acceptance means acknowledging risks and consciously operating with them rather than mitigating. This decision should be documented, approved by senior management, and accompanied by compensating controls like enhanced monitoring, segmentation, and incident response procedures.",
    
    475: "Encrypted connections are critical for cloud-based IoT management platforms. IoT devices transmit sensitive data including sensor readings, control commands, and configuration information. Encrypted connections using TLS/SSL protect data from interception, eavesdropping, and tampering during transmission between devices and cloud platforms. Without encryption, attackers could steal data, inject malicious commands, or compromise device integrity.",
    
    476: "Buffer overflow attacks can compromise RTOS (Real-Time Operating Systems). RTOS are specialized for embedded systems requiring deterministic, time-critical responses. Many RTOS implementations lack modern memory protection features like DEP or ASLR, making them vulnerable to buffer overflows. Attackers exploit these to execute arbitrary code, crash systems, or gain unauthorized control, particularly concerning in industrial control systems, medical devices, and automotive systems.",
    
    477: "Cold sites are best low-cost standby solutions including hardware and internet access. Cold sites provide physical space, power, cooling, and network connectivity but not pre-configured servers or current data. Organizations must bring equipment and restore data from backups, resulting in longer recovery times (days to weeks). However, minimal ongoing costs make cold sites ideal for budget-conscious organizations tolerating longer recovery periods.",
    
    478: "Race condition vulnerabilities occur when timing or event sequences affect process outcomes, allowing attackers to exploit windows between resource checking and usage. In SQL update scenarios, attackers exploit temporary fields by replacing them before proper validation. Race conditions are dangerous in multi-threaded applications or database operations where multiple processes access shared resources. Time-of-check to time-of-use (TOCTOU) gaps create exploitation opportunities.",
    
    479: "Internal auditing is best for frequent, detailed compliance reviews. Internal audits are performed by organization staff, allowing regular, in-depth assessments of security controls, policies, and procedures. Unlike external audits occurring periodically, internal audits can be scheduled as frequently as needed. Internal auditors have detailed organizational knowledge and provide actionable recommendations while tracking remediation progress.",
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
print(f"📝 Batch 5 FINAL abgeschlossen")
print(f"Gesamt: {101 + updated_count} von 124 Fragen")
print(f"\n🎉 ALLE FEHLENDEN EXPLANATIONS HINZUGEFÜGT!")

"""
Batch 2: Generiert Explanations für IDs 381-394 und weitere
"""
import json

# Lade alle Fragen
with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Erstelle Mapping
questions_dict = {q['id']: q for q in questions}

# Batch 2 Explanations
explanations = {
    381: "When conducting an audit of a risk management program, an internal auditor should first check policies and procedures. These documents form the foundation of the risk management program and define how risks are identified, assessed, mitigated, and monitored. Policies establish the organization's risk appetite and governance structure, while procedures provide step-by-step instructions for implementing risk management activities. Without proper policies and procedures, other risk management activities like asset management and vulnerability assessments lack structure and consistency. The auditor can then verify that actual practices align with documented policies.",
    
    382: "A maintenance window is a scheduled period during which system changes, updates, or maintenance activities can be performed with minimal impact on business operations. When upgrading router firmware, administrators should follow the maintenance window schedule to ensure the upgrade occurs during off-peak hours when network disruption will have the least impact on users. Maintenance windows typically include change approval processes, rollback plans, communication protocols to stakeholders, and testing procedures. This approach balances the need for security updates with business continuity requirements and provides a structured framework for managing changes.",
    
    383: "A self-signed certificate is a digital certificate that is signed by the same entity whose identity it certifies, rather than by a trusted certificate authority (CA). When accessing an internal website that uses a self-signed certificate, browsers display security warnings stating the site is insecure because the certificate is not issued by a CA in the browser's trusted root store. Self-signed certificates are commonly used for internal systems, development environments, or testing purposes where the cost and administrative overhead of CA-issued certificates is not justified. However, they provide no third-party assurance of identity to users.",
    
    384: "Scanning email traffic inline is the most effective method to prevent employees from receiving malicious attachments. Inline scanning intercepts email messages as they pass through the mail gateway, inspecting attachments in real-time before delivery to recipients. This allows the security solution to detect and block malware, ransomware, phishing attachments, and other threats before they reach user inboxes. Inline scanning can use multiple detection methods including signature-based detection, heuristic analysis, sandboxing, and machine learning to identify malicious content. This proactive approach is more effective than relying on endpoint protection alone.",
    
    385: "When a private key is stolen and a new certificate is issued, the Certificate Revocation List (CRL) must be updated next. The CRL is a list maintained by the certificate authority that contains serial numbers of certificates that have been revoked before their expiration date. By adding the compromised certificate to the CRL, the CA informs relying parties that the certificate should no longer be trusted. Clients and servers check the CRL (or use OCSP - Online Certificate Status Protocol) to verify certificate validity before establishing secure connections, ensuring compromised certificates cannot be used for man-in-the-middle attacks or impersonation.",
    
    386: "When a legacy system that is critical to infrastructure cannot be replaced, the main consideration is that it represents a single point of failure (SPOF). A SPOF is a component whose failure would cause the entire system or process to fail. Legacy systems often lack redundancy, vendor support, security updates, and modern security features, making them vulnerable to failures and attacks. Organizations must implement compensating controls such as network segmentation to isolate the legacy system, enhanced monitoring and logging, backup systems for data recovery, strict access controls, and comprehensive incident response plans to mitigate the risks associated with this single point of failure.",
    
    387: "Vishing (voice phishing) is a social engineering attack conducted over the phone where attackers impersonate legitimate organizations to trick victims into revealing sensitive information. In this scenario, the attacker is using caller ID spoofing to make the call appear to come from the company's main number, adding credibility to the scam. Vishing attacks often target credit card information, social security numbers, banking credentials, or login credentials. The combination of phone calls and spoofed caller ID makes vishing particularly effective because people tend to trust phone communications more than emails and may be caught off-guard by unexpected calls.",
    
    388: "IPSec (Internet Protocol Security) is the best choice for ensuring secure communication of sensitive data within a private cloud environment. IPSec provides encryption, authentication, and integrity protection for IP packets at the network layer. It can operate in transport mode (encrypting only the payload) or tunnel mode (encrypting the entire packet including headers), making it ideal for securing communications between cloud resources, virtual machines, and data centers. IPSec supports various encryption algorithms (AES, 3DES) and authentication methods, and can be used to create secure VPN tunnels for protecting data in transit within cloud infrastructures.",
    
    389: "Time-based access control restricts access to resources based on specific time periods, such as working hours versus non-working hours. This control allows organizations to enforce policies that permit certain actions (like copying files from virtual desktops) during business hours (e.g., 8 AM to 6 PM on weekdays) while automatically restricting them during evenings, weekends, or holidays. Time-based access control is particularly useful for preventing data exfiltration during off-hours when security monitoring may be reduced and suspicious activities are less likely to be noticed immediately. It can be implemented through group policies, access control lists, or identity management systems.",
    
    390: "Data retention refers to policies and practices for maintaining backups and archives of data for specified periods, even after the original data or devices have been destroyed. Legal departments often require data retention to comply with regulatory requirements (like GDPR, HIPAA, SOX), support litigation holds, or maintain records for potential legal proceedings. Even when physical devices are shredded and recycled by third parties, organizations must maintain accessible backups of the data that was on those devices for the duration specified by retention policies, which may range from months to years depending on the type of data, industry regulations, and legal requirements.",
    
    391: "Shadow IT describes the use of information technology systems, devices, software, applications, or services without explicit organizational approval or oversight. When the research and development department accesses company services without using the company VPN, they are engaging in shadow IT by bypassing established security controls. Shadow IT poses significant security risks because it circumvents security policies, lacks proper monitoring, may expose sensitive data to unauthorized access, and creates compliance issues. Organizations combat shadow IT through security awareness training, providing approved alternatives that meet user needs, implementing network access controls, and using cloud access security brokers (CASB).",
    
    392: "Risk acceptance is the appropriate risk treatment when a system cannot be modified, must stay online, and is critical to business operations despite no longer receiving vendor support. Risk acceptance means acknowledging the risk exists and consciously deciding to operate with that risk rather than implementing controls to mitigate, transfer, or avoid it. This decision should be formally documented, approved by senior management with clear understanding of potential consequences, and reviewed periodically. Organizations accepting risk for unsupported systems should implement compensating controls where possible, such as enhanced monitoring, network segmentation, strict access controls, and comprehensive incident response procedures.",
    
    393: "An encrypted connection is the most critical security measure when using a cloud-based platform for IoT (Internet of Things) management. IoT devices often transmit sensitive data including sensor readings, control commands, configuration information, and potentially personal data. Encrypted connections using protocols like TLS/SSL or DTLS protect this data from interception, eavesdropping, and tampering as it travels between IoT devices and the cloud platform. Without encryption, attackers could intercept communications to steal data, inject malicious commands, or compromise device integrity. Encryption is fundamental to maintaining confidentiality and integrity in IoT deployments, especially when devices communicate over public networks.",
    
    394: "Buffer overflow attacks can be used to compromise systems running RTOS (Real-Time Operating Systems). RTOS are specialized operating systems designed for embedded systems and devices that require deterministic, time-critical responses. Many RTOS implementations are written in C or C++ and may lack modern memory protection features like DEP (Data Execution Prevention) or ASLR (Address Space Layout Randomization), making them vulnerable to buffer overflow attacks. Attackers can exploit buffer overflows to execute arbitrary code, crash the system, or gain unauthorized control. This is particularly concerning in industrial control systems (ICS), medical devices, automotive systems, and other critical infrastructure that rely on RTOS for real-time operations.",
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
print(f"📝 Batch 2 abgeschlossen")
print(f"Gesamt bisher: {27 + updated_count} von 124 Fragen")

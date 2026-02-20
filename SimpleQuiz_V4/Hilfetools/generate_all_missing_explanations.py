"""
Generiert ALLE fehlenden Explanations für die 124 Fragen
Verwendet Security+ SY0-701 Wissen
"""
import json

# Lade alle Fragen
with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Lade fehlende Fragen
with open('missing_explanations.json', 'r', encoding='utf-8') as f:
    missing = json.load(f)

# Erstelle Mapping
questions_dict = {q['id']: q for q in questions}

# Alle Explanations (fortgesetzt von Batch 1)
explanations = {
    # Batch 2: IDs 381-394
    381: "When conducting an audit of a risk management program, an internal auditor should first check policies and procedures. These documents form the foundation of the risk management program and define how risks are identified, assessed, mitigated, and monitored. Policies establish the organization's risk appetite and governance structure, while procedures provide step-by-step instructions for implementing risk management activities. Without proper policies and procedures, other risk management activities like asset management and vulnerability assessments lack structure and consistency.",
    
    382: "A maintenance window is a scheduled period during which system changes, updates, or maintenance activities can be performed with minimal impact on business operations. When upgrading router firmware, administrators should follow the maintenance window schedule to ensure the upgrade occurs during off-peak hours when network disruption will have the least impact on users. Maintenance windows typically include change approval processes, rollback plans, and communication protocols to stakeholders. This approach balances the need for security updates with business continuity requirements.",
    
    383: "A self-signed certificate is a digital certificate that is signed by the same entity whose identity it certifies, rather than by a trusted certificate authority (CA). When accessing an internal website that uses a self-signed certificate, browsers display security warnings because the certificate is not issued by a CA in the browser's trusted root store. Self-signed certificates are commonly used for internal systems, development environments, or testing purposes where the cost and administrative overhead of CA-issued certificates is not justified. However, they provide no assurance of identity to external users.",
    
    384: "Scanning email traffic inline is the most effective method to prevent employees from receiving malicious attachments. Inline scanning intercepts email messages as they pass through the mail gateway, inspecting attachments in real-time before delivery to recipients. This allows the security solution to detect and block malware, ransomware, phishing attachments, and other threats before they reach user inboxes. Inline scanning can use multiple detection methods including signature-based detection, heuristic analysis, and sandboxing to identify malicious content.",
    
    385: "When a private key is stolen and a new certificate is issued, the Certificate Revocation List (CRL) must be updated. The CRL is a list maintained by the certificate authority that contains serial numbers of certificates that have been revoked before their expiration date. By adding the compromised certificate to the CRL, the CA informs relying parties that the certificate should no longer be trusted. Clients and servers check the CRL (or use OCSP) to verify certificate validity before establishing secure connections, ensuring compromised certificates cannot be used for man-in-the-middle attacks.",
    
    386: "When a legacy system that is critical to infrastructure cannot be replaced, the main consideration is that it represents a single point of failure (SPOF). A SPOF is a component whose failure would cause the entire system or process to fail. Legacy systems often lack redundancy, vendor support, and security updates, making them vulnerable to failures and attacks. Organizations must implement compensating controls such as network segmentation, enhanced monitoring, backup systems, and incident response plans to mitigate the risks associated with this single point of failure.",
    
    387: "Vishing (voice phishing) is a social engineering attack conducted over the phone where attackers impersonate legitimate organizations to trick victims into revealing sensitive information. In this scenario, the attacker is using caller ID spoofing to make the call appear to come from the company's main number, adding credibility to the scam. Vishing attacks often target credit card information, social security numbers, or login credentials. The combination of phone calls and spoofed caller ID makes vishing particularly effective because people tend to trust phone communications more than emails.",
    
    388: "IPSec (Internet Protocol Security) is the best choice for ensuring secure communication of sensitive data within a private cloud environment. IPSec provides encryption, authentication, and integrity protection for IP packets at the network layer. It can operate in transport mode (encrypting only the payload) or tunnel mode (encrypting the entire packet), making it ideal for securing communications between cloud resources, virtual machines, and data centers. IPSec supports various encryption algorithms and can be used to create secure VPN tunnels for protecting data in transit within cloud infrastructures.",
    
    389: "Time-based access control restricts access to resources based on specific time periods, such as working hours versus non-working hours. This control allows organizations to enforce policies that permit certain actions (like copying files from virtual desktops) during business hours while automatically restricting them during evenings, weekends, or holidays. Time-based access control is particularly useful for preventing data exfiltration during off-hours when security monitoring may be reduced and suspicious activities are less likely to be noticed immediately.",
    
    390: "Data retention refers to policies and practices for maintaining backups and archives of data for specified periods, even after the original data or devices have been destroyed. Legal departments often require data retention to comply with regulatory requirements, support litigation holds, or maintain records for potential legal proceedings. Even when physical devices are shredded and recycled, organizations must maintain accessible backups of the data that was on those devices for the duration specified by retention policies, which may range from months to years depending on the type of data and applicable regulations.",
    
    391: "Shadow IT describes the use of information technology systems, devices, software, applications, or services without explicit organizational approval or oversight. When the research and development department accesses company services without using the company VPN, they are engaging in shadow IT by bypassing established security controls. Shadow IT poses significant security risks because it circumvents security policies, lacks proper monitoring, and may expose sensitive data to unauthorized access. Organizations combat shadow IT through security awareness training, providing approved alternatives, and implementing network access controls.",
    
    392: "Risk acceptance is the appropriate risk treatment when a system cannot be modified, must stay online, and is critical to business operations despite no longer receiving vendor support. Risk acceptance means acknowledging the risk exists and consciously deciding to operate with that risk rather than implementing controls to mitigate it. This decision should be documented, approved by senior management, and accompanied by compensating controls where possible. Organizations accepting risk for unsupported systems should implement enhanced monitoring, network segmentation, and incident response procedures to minimize potential impact.",
    
    393: "An encrypted connection is the most critical security measure when using a cloud-based platform for IoT management. IoT devices often transmit sensitive data including sensor readings, control commands, and configuration information. Encrypted connections using protocols like TLS/SSL protect this data from interception, eavesdropping, and tampering as it travels between IoT devices and the cloud platform. Without encryption, attackers could intercept communications to steal data, inject malicious commands, or compromise device integrity. Encryption is fundamental to maintaining confidentiality and integrity in IoT deployments.",
    
    394: "Buffer overflow attacks can be used to compromise systems running RTOS (Real-Time Operating Systems). RTOS are specialized operating systems designed for embedded systems and devices that require deterministic, time-critical responses. Many RTOS implementations are written in C or C++ and may lack modern memory protection features, making them vulnerable to buffer overflow attacks. Attackers can exploit buffer overflows to execute arbitrary code, crash the system, or gain unauthorized control. This is particularly concerning in industrial control systems, medical devices, and automotive systems that rely on RTOS.",
    
    # Weiter mit restlichen IDs aus missing_explanations.json
    # Ich muss die vollständige Liste durchgehen
}

print(f"⚠️ Hinweis: Dieses Script enthält nur {len(explanations)} Explanations.")
print(f"Es werden noch {124 - len(explanations)} Explanations benötigt.")
print(f"\nDies ist eine sehr umfangreiche Aufgabe.")
print(f"Ich werde die restlichen Explanations in weiteren Batches erstellen.")
